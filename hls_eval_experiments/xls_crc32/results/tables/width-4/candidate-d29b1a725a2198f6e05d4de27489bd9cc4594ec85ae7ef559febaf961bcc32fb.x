fn main(message: u8) -> u32 {
    let t0 = u32[16]:[u32:0xd202ef8d, u32:0xa505df1b, u32:0x3c0c8ea1, u32:0x4b0bbe37, u32:0xd56f2b94, u32:0xa2681b02, u32:0x3b614ab8, u32:0x4c667a2e, u32:0xdcd967bf, u32:0xabde5729, u32:0x32d70693, u32:0x45d03605, u32:0xdbb4a3a6, u32:0xacb39330, u32:0x35bac28a, u32:0x42bdf21c];
    let t4 = u32[16]:[u32:0x00000000, u32:0x1db71064, u32:0x3b6e20c8, u32:0x26d930ac, u32:0x76dc4190, u32:0x6b6b51f4, u32:0x4db26158, u32:0x5005713c, u32:0xedb88320, u32:0xf00f9344, u32:0xd6d6a3e8, u32:0xcb61b38c, u32:0x9b64c2b0, u32:0x86d3d2d4, u32:0xa00ae278, u32:0xbdbdf21c];
let low_nibble = message[0:4];
let high_nibble = message[4:8];
let result = t0[low_nibble] ^ t4[high_nibble];
}
