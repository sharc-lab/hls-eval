// Copyright 2021 The XLS Authors
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// See the License for the specific language governing permissions and
// limitations under the License.

////////////////////////////////////////////////////////////////////////////////
// Linear-feedback shift register (LFSR)
// A parametric function to compute the next value of an LFSR counter.
// Taps can be specified to have varying periods for a given number of bits.
//
// For example, lfsr(u5:4, u5:0b10100) computes the value that comes after 4
// in a 5-bit LFSR with taps on bits 2 and 4.
////////////////////////////////////////////////////////////////////////////////

pub fn lfsr<BIT_WIDTH: u32>
    (current_value: uN[BIT_WIDTH], tap_mask: uN[BIT_WIDTH]) -> uN[BIT_WIDTH] {
    // Compute the new bit from the taps
    let new_bit = for (index, xor_bit): (u32, u1) in u32:0..BIT_WIDTH {
        if tap_mask[index+:u1] == u1:0 { xor_bit } else { xor_bit ^ current_value[index+:u1] }
    }(u1:0);

    // Kick the high bit and insert the new bit
    current_value[u32:0+:uN[BIT_WIDTH - u32:1]] ++ new_bit
}

////////////////////////////////////////////////////////////////////////////////

fn main(message: u32) -> u32 {
    for (_, state): (u32, u32) in u32:0..u32:8 {
        lfsr(state, u32:2149580803)
    }(message)
}

#[test]
fn fixed_taps_reference_vectors() {
    assert_eq(main(u32:0), u32:0);
    assert_eq(main(u32:4294967295), u32:4294967149);
    assert_eq(main(u32:2309737967), u32:2882400094);
    assert_eq(main(u32:305419896), u32:878082228);
    assert_eq(main(u32:1), u32:438);
    assert_eq(main(u32:2), u32:731);
    assert_eq(main(u32:4), u32:1024);
    assert_eq(main(u32:8), u32:2048);
    assert_eq(main(u32:16), u32:4096);
    assert_eq(main(u32:32), u32:8192);
    assert_eq(main(u32:64), u32:16384);
    assert_eq(main(u32:128), u32:32768);
    assert_eq(main(u32:256), u32:65536);
    assert_eq(main(u32:512), u32:131072);
    assert_eq(main(u32:1024), u32:262144);
    assert_eq(main(u32:2048), u32:524288);
    assert_eq(main(u32:4096), u32:1048576);
    assert_eq(main(u32:8192), u32:2097152);
    assert_eq(main(u32:16384), u32:4194305);
    assert_eq(main(u32:32768), u32:8388611);
    assert_eq(main(u32:65536), u32:16777222);
    assert_eq(main(u32:131072), u32:33554445);
    assert_eq(main(u32:262144), u32:67108891);
    assert_eq(main(u32:524288), u32:134217782);
    assert_eq(main(u32:1048576), u32:268435565);
    assert_eq(main(u32:2097152), u32:536871131);
    assert_eq(main(u32:4194304), u32:1073741824);
    assert_eq(main(u32:8388608), u32:2147483648);
    assert_eq(main(u32:16777216), u32:1);
    assert_eq(main(u32:33554432), u32:3);
    assert_eq(main(u32:67108864), u32:6);
    assert_eq(main(u32:134217728), u32:13);
    assert_eq(main(u32:268435456), u32:27);
    assert_eq(main(u32:536870912), u32:54);
    assert_eq(main(u32:1073741824), u32:109);
    assert_eq(main(u32:2147483648), u32:219);
}
