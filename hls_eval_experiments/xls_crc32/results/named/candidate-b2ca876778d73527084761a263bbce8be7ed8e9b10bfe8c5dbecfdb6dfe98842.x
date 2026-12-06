fn main(message: u8) -> u32 {
    let masks = u8[32]:[u8:4, u8:9, u8:19, u8:38, u8:77, u8:154, u8:48, u8:97, u8:194, u8:128, u8:4, u8:8, u8:17, u8:35, u8:70, u8:140, u8:29, u8:59, u8:119, u8:238, u8:216, u8:180, u8:108, u8:216, u8:181, u8:111, u8:223, u8:186, u8:113, u8:227, u8:195, u8:130];
    let base = u32:3523407757;
    for (position, out_word): (u32, u32) in u32:0..u32:32 {
        let input_bits = message;
        let selector = masks[position];
out_word = (xor_reduce((input_bits & selector)) << position) ^ out_word;
    }(base)
}
