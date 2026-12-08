fn fn_twice(x: u8) -> u8 {
    let v = x;
    let u32_value = u32:1;
    let u8_value = u8:0;
    let u8_value_128 = u8:128;
    let u8_value_1d = u8:0x1d;
    let u8_value_1b = u8:0x1b;

    let result = (v << u32_value) ^ (if v >= u8_value_128 { u8_value_1d } else { u8_value });
    result
}
fn main(message: u32) -> u32 {
    let a0 = message[24+:u8];
    let a1 = message[16+:u8];
    let a2 = message[8+:u8];
    let a3 = message[0+:u8];
    let total = (a0 ^ a1) ^ (a2 ^ a3);
    let b0 = (total ^ a0) ^ twice(a0 ^ a1);
    let b1 = (total ^ a1) ^ twice(a1 ^ a2);
    let b2 = (total ^ a2) ^ twice(a2 ^ a3);
    let b3 = (total ^ a3) ^ twice(a3 ^ a0);
    b0 ++ b1 ++ b2 ++ b3
}
