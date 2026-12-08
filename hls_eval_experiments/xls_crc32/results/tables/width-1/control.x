fn main(message: u8) -> u32 {
    let t0 = u32[2]:[u32:0xd202ef8d, u32:0xa505df1b];
    let t1 = u32[2]:[u32:0x00000000, u32:0xee0e612c];
    let t2 = u32[2]:[u32:0x00000000, u32:0x076dc419];
    let t3 = u32[2]:[u32:0x00000000, u32:0x0edb8832];
    let t4 = u32[2]:[u32:0x00000000, u32:0x1db71064];
    let t5 = u32[2]:[u32:0x00000000, u32:0x3b6e20c8];
    let t6 = u32[2]:[u32:0x00000000, u32:0x76dc4190];
    let t7 = u32[2]:[u32:0x00000000, u32:0xedb88320];
    t0[message[0+:u1]] ^ t1[message[1+:u1]] ^ t2[message[2+:u1]] ^ t3[message[3+:u1]] ^ t4[message[4+:u1]] ^ t5[message[5+:u1]] ^ t6[message[6+:u1]] ^ t7[message[7+:u1]]
}
