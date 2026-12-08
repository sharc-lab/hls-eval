fn xtime(x: u8) -> u8 {
    let x = x as u32;
    let result = x << 1;
    if result & 0x100 != 0 {
        result ^ 0x11b
    } else {
        result
    }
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
