
import std;
fn main(message: u8) -> u32 {
    let mut crc = U32_MAX;
    for i in 0..8 {
        let mask = -(crc & 1);
        crc = (crc >> 1) ^ (0xEDB88320 & mask);
    }
    crc ^ U32_MAX
}