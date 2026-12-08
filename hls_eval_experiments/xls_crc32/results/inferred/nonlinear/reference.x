fn main(message: u32) -> u32 {
    message ^ ((message & (message >> u32:1)) & u32:1)
}
#[test]
fn witness() { assert_eq(main(u32:3), u32:2); }
