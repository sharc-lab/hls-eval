// Copyright 2020 The XLS Authors
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

// Performs a table-less crc32 of the input data as in Hacker's Delight:
// https://www.hackersdelight.org/hdcodetxt/crc.c.txt (roughly flavor b)

import std;

const U32_MAX = std::unsigned_max_value<u32:32>();

fn crc32_one_byte(byte: u8, polynomial: u32, crc: u32) -> u32 {
    let crc = crc ^ (byte as u32);
    // 8 rounds of updates.
    for (_, crc): (u32, u32) in u32:0..u32:8 {
        let mask = -(crc & u32:1);
        (crc >> u32:1) ^ (polynomial & mask)
    }(crc)
}

fn main(message: u16) -> u32 {
    let state = U32_MAX;
    let state = crc32_one_byte(message[0+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[8+:u8], u32:0xEDB88320, state);
    state ^ U32_MAX
}

#[test]
fn against_zlib() {
    assert_eq(main(u16:0), u32:1104745215);
    assert_eq(main(u16:1), u32:1489118142);
    assert_eq(main(u16:2), u32:1945071741);
    assert_eq(main(u16:4), u32:632674299);
    assert_eq(main(u16:8), u32:2298517751);
    assert_eq(main(u16:16), u32:186319022);
    assert_eq(main(u16:32), u32:3562878557);
    assert_eq(main(u16:64), u32:2980077050);
    assert_eq(main(u16:106), u32:3737883090);
    assert_eq(main(u16:128), u32:2052754100);
    assert_eq(main(u16:256), u32:920527465);
    assert_eq(main(u16:512), u32:2950132691);
    assert_eq(main(u16:1024), u32:1186256614);
    assert_eq(main(u16:1516), u32:3279444624);
    assert_eq(main(u16:1534), u32:3146525251);
    assert_eq(main(u16:2048), u32:1325570765);
    assert_eq(main(u16:3855), u32:1459491745);
    assert_eq(main(u16:4096), u32:1550713499);
    assert_eq(main(u16:4565), u32:3609592663);
    assert_eq(main(u16:4980), u32:2385833939);
    assert_eq(main(u16:8192), u32:2058826295);
    assert_eq(main(u16:8889), u32:2713601770);
    assert_eq(main(u16:9923), u32:1929581455);
    assert_eq(main(u16:10827), u32:2314161639);
    assert_eq(main(u16:13318), u32:909590988);
    assert_eq(main(u16:13401), u32:185860183);
    assert_eq(main(u16:16069), u32:909454431);
    assert_eq(main(u16:16384), u32:923095919);
    assert_eq(main(u16:17553), u32:1479683117);
    assert_eq(main(u16:17773), u32:2537337354);
    assert_eq(main(u16:20193), u32:2547563717);
    assert_eq(main(u16:20334), u32:1556351191);
    assert_eq(main(u16:20843), u32:3686580721);
    assert_eq(main(u16:21033), u32:2163916236);
    assert_eq(main(u16:22822), u32:2427484299);
    assert_eq(main(u16:23158), u32:3003282533);
    assert_eq(main(u16:25433), u32:4263232512);
    assert_eq(main(u16:25467), u32:1504281120);
    assert_eq(main(u16:26091), u32:3247156495);
    assert_eq(main(u16:26387), u32:4091586454);
    assert_eq(main(u16:29770), u32:472318037);
    assert_eq(main(u16:30557), u32:2158876025);
    assert_eq(main(u16:31507), u32:3890346969);
    assert_eq(main(u16:32755), u32:3203583020);
    assert_eq(main(u16:32768), u32:2892075487);
    assert_eq(main(u16:33266), u32:4260110966);
    assert_eq(main(u16:34438), u32:685443879);
    assert_eq(main(u16:35684), u32:975365876);
    assert_eq(main(u16:38971), u32:2210391729);
    assert_eq(main(u16:41432), u32:2850672278);
    assert_eq(main(u16:41506), u32:3736311323);
    assert_eq(main(u16:41914), u32:271361695);
    assert_eq(main(u16:41991), u32:3743671241);
    assert_eq(main(u16:42819), u32:3527358578);
    assert_eq(main(u16:42886), u32:1689394041);
    assert_eq(main(u16:44187), u32:202157805);
    assert_eq(main(u16:45006), u32:1388926534);
    assert_eq(main(u16:45390), u32:2470835054);
    assert_eq(main(u16:46612), u32:1299567379);
    assert_eq(main(u16:47033), u32:568008993);
    assert_eq(main(u16:47620), u32:234982761);
    assert_eq(main(u16:48178), u32:1853798697);
    assert_eq(main(u16:49652), u32:3714761824);
    assert_eq(main(u16:51576), u32:1149737749);
    assert_eq(main(u16:53038), u32:1090897138);
    assert_eq(main(u16:53652), u32:2770386851);
    assert_eq(main(u16:54714), u32:2840228502);
    assert_eq(main(u16:54752), u32:3911108424);
    assert_eq(main(u16:55486), u32:3013069615);
    assert_eq(main(u16:56317), u32:4056581715);
    assert_eq(main(u16:56768), u32:1916890072);
    assert_eq(main(u16:56875), u32:1455558725);
    assert_eq(main(u16:59041), u32:3215775770);
    assert_eq(main(u16:59088), u32:2307428525);
    assert_eq(main(u16:60529), u32:3728864283);
    assert_eq(main(u16:63370), u32:2741765505);
    assert_eq(main(u16:64098), u32:1266286808);
    assert_eq(main(u16:64470), u32:3168033778);
    assert_eq(main(u16:64589), u32:2953158016);
    assert_eq(main(u16:64704), u32:1042840454);
    assert_eq(main(u16:65103), u32:1815977518);
    assert_eq(main(u16:65535), u32:4294901760);
}
