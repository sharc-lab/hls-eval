
import std;
fn main(message: u8) -> u32 {
    let masks = u32[8]:[u32:0x77073096, u32:0xee0e612c, u32:0x076dc419, u32:0x0edb8832, u32:0x1db71064, u32:0x3b6e20c8, u32:0x76dc4190, u32:0xedb88320];
    let mut acc = u32:0xd202ef8d;
    for (i, acc): (u32, u32) in u32:0..u32:8 {
        let mask = -(acc & u32:1);
        acc = (acc >> u32:1) ^ (masks[i] & mask);
    }
    acc
}