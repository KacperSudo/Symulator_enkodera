module tb_top_encoder;

reg clk;
reg uart_rx_i;
wire uart_tx_o;
wire enc_a;
wire enc_b;
wire enc_z;
wire enc_step;
wire [5:0] led;

initial begin
    $from_myhdl(
        clk,
        uart_rx_i
    );
    $to_myhdl(
        uart_tx_o,
        enc_a,
        enc_b,
        enc_z,
        enc_step,
        led
    );
end

top_encoder dut(
    clk,
    uart_rx_i,
    uart_tx_o,
    enc_a,
    enc_b,
    enc_z,
    enc_step,
    led
);

endmodule
