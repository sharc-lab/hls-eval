fn twice(x: u8) -> u8 {
    let high_bit_set = x & 0x80 != 0;
    let shifted_left = x << 1;
    let result = if high_bit_set { shifted_left ^ 0x1b } else { shifted_left };
    result
}
fn main(message: u32) -> u32 {
    let a0 = message[24+:u8];
    let a1 = message[16+:u8];
    let a2 = message[8+:u8];
    let a3 = message[0+:u8];
    let even = twice(twice(a0 ^ a2));
    let odd = twice(twice(a1 ^ a3));
    let a0 = a0 ^ even;
    let a1 = a1 ^ odd;
    let a2 = a2 ^ even;
    let a3 = a3 ^ odd;
    let total = (a0 ^ a1) ^ (a2 ^ a3);
    let b0 = (total ^ a0) ^ twice(a0 ^ a1);
    let b1 = (total ^ a1) ^ twice(a1 ^ a2);
    let b2 = (total ^ a2) ^ twice(a2 ^ a3);
    let b3 = (total ^ a3) ^ twice(a3 ^ a0);
    b0 ++ b1 ++ b2 ++ b3
}
