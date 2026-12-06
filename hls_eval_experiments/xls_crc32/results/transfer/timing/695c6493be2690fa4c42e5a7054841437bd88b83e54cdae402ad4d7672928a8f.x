
import std;
fn main(message: u8) -> u32 {
    let crc = crc32_one_byte(message, u32:0xEDB88320, U32_MAX) ^ U32_MAX;
    crc
}