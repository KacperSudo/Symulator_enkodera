`timescale 1ns/10ps
// Test wygenerowanego Veriloga: odczyt ID, NCO naprzód, odczyt pozycji (27 MHz, 115200 bd).
module tb;
    reg clk = 0; always #18.518 clk = ~clk;
    reg rx = 1; wire tx, a, b, z, st; wire [5:0] led;
    top_encoder dut(.clk(clk), .uart_rx_i(rx), .uart_tx_o(tx), .enc_a(a), .enc_b(b), .enc_z(z), .enc_step(st), .led(led));
    localparam real BIT = 1e9/115200;
    task sb(input [7:0] x); integer i; begin
        rx = 0; #(BIT); for (i=0;i<8;i=i+1) begin rx = x[i]; #(BIT); end rx = 1; #(BIT); end endtask
    task req(input [7:0] c, input [7:0] ad, input [31:0] d); reg [7:0] k; begin
        k = c ^ ad ^ d[7:0] ^ d[15:8] ^ d[23:16] ^ d[31:24];
        sb(8'hA5); sb(c); sb(ad); sb(d[7:0]); sb(d[15:8]); sb(d[23:16]); sb(d[31:24]); sb(k); end endtask
    reg [7:0] r [0:6]; integer n;
    task rsp; integer i, j; begin
        for (j=0;j<7;j=j+1) begin @(negedge tx); #(BIT*1.5); for (i=0;i<8;i=i+1) begin r[j][i] = tx; #(BIT); end end end endtask
    integer arise = 0; always @(posedge a) arise = arise + 1;
    initial begin
        #20000;
        fork req("R", 8'h04, 0); rsp; join
        $display("ID: %h %h %h %h %h %h %h", r[0],r[1],r[2],r[3],r[4],r[5],r[6]);
        if ({r[5],r[4],r[3],r[2]} != 32'h454E4331) $display("BLAD ID");
        fork req("W", 8'h01, 32'd159072863); rsp; join     // NCO: 1 MHz krokow (27e6*x/2^32)
        fork req("W", 8'h00, 32'd5); rsp; join             // EN | NCO
        #1000000;                                          // 1 ms
        fork req("W", 8'h00, 32'd4); rsp; join             // stop
        fork req("R", 8'h03, 0); rsp; join
        $display("POS = %0d, zbocza A = %0d", {r[5],r[4],r[3],r[2]}, arise);
        $finish;
    end
endmodule
