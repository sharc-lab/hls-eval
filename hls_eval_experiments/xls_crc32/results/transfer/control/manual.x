fn main(message: u8) -> u32 {
    (((((u32:0x77073096 & -(((message as u32) >> u32:0) & u32:1)) ^ (u32:0xee0e612c & -(((message as u32) >> u32:1) & u32:1))) ^ ((u32:0x076dc419 & -(((message as u32) >> u32:2) & u32:1)) ^ (u32:0x0edb8832 & -(((message as u32) >> u32:3) & u32:1)))) ^ (((u32:0x1db71064 & -(((message as u32) >> u32:4) & u32:1)) ^ (u32:0x3b6e20c8 & -(((message as u32) >> u32:5) & u32:1))) ^ ((u32:0x76dc4190 & -(((message as u32) >> u32:6) & u32:1)) ^ (u32:0xedb88320 & -(((message as u32) >> u32:7) & u32:1))))) ^ u32:0xd202ef8d)
}
