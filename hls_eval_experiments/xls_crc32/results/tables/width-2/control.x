fn main(message: u8) -> u32 {
    let t0 = u32[4]:[u32:0xd202ef8d, u32:0xa505df1b, u32:0x3c0c8ea1, u32:0x4b0bbe37];
    let t2 = u32[4]:[u32:0x00000000, u32:0x076dc419, u32:0x0edb8832, u32:0x09b64c2b];
    let t4 = u32[4]:[u32:0x00000000, u32:0x1db71064, u32:0x3b6e20c8, u32:0x26d930ac];
    let t6 = u32[4]:[u32:0x00000000, u32:0x76dc4190, u32:0xedb88320, u32:0x9b64c2b0];
    t0[message[0+:u2]] ^ t2[message[2+:u2]] ^ t4[message[4+:u2]] ^ t6[message[6+:u2]]
}
