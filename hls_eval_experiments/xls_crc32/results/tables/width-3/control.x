fn main(message: u8) -> u32 {
    let t0 = u32[8]:[u32:0xd202ef8d, u32:0xa505df1b, u32:0x3c0c8ea1, u32:0x4b0bbe37, u32:0xd56f2b94, u32:0xa2681b02, u32:0x3b614ab8, u32:0x4c667a2e];
    let t3 = u32[8]:[u32:0x00000000, u32:0x0edb8832, u32:0x1db71064, u32:0x136c9856, u32:0x3b6e20c8, u32:0x35b5a8fa, u32:0x26d930ac, u32:0x2802b89e];
    let t6 = u32[4]:[u32:0x00000000, u32:0x76dc4190, u32:0xedb88320, u32:0x9b64c2b0];
    t0[message[0+:u3]] ^ t3[message[3+:u3]] ^ t6[message[6+:u2]]
}
