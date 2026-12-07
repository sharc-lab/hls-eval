// Copyright 2022 The XLS Authors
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
pub const GF_MUL_9_TBL = u8[256]:[
    // 00-0f
    u8:0x00, u8:0x09, u8:0x12, u8:0x1b, u8:0x24, u8:0x2d, u8:0x36, u8:0x3f,
    u8:0x48, u8:0x41, u8:0x5a, u8:0x53, u8:0x6c, u8:0x65, u8:0x7e, u8:0x77,
    // 10-1f
    u8:0x90, u8:0x99, u8:0x82, u8:0x8b, u8:0xb4, u8:0xbd, u8:0xa6, u8:0xaf,
    u8:0xd8, u8:0xd1, u8:0xca, u8:0xc3, u8:0xfc, u8:0xf5, u8:0xee, u8:0xe7,
    // 20-2f
    u8:0x3b, u8:0x32, u8:0x29, u8:0x20, u8:0x1f, u8:0x16, u8:0x0d, u8:0x04,
    u8:0x73, u8:0x7a, u8:0x61, u8:0x68, u8:0x57, u8:0x5e, u8:0x45, u8:0x4c,
    // 30-3f
    u8:0xab, u8:0xa2, u8:0xb9, u8:0xb0, u8:0x8f, u8:0x86, u8:0x9d, u8:0x94,
    u8:0xe3, u8:0xea, u8:0xf1, u8:0xf8, u8:0xc7, u8:0xce, u8:0xd5, u8:0xdc,
    // 40-4f
    u8:0x76, u8:0x7f, u8:0x64, u8:0x6d, u8:0x52, u8:0x5b, u8:0x40, u8:0x49,
    u8:0x3e, u8:0x37, u8:0x2c, u8:0x25, u8:0x1a, u8:0x13, u8:0x08, u8:0x01,
    // 50-5f
    u8:0xe6, u8:0xef, u8:0xf4, u8:0xfd, u8:0xc2, u8:0xcb, u8:0xd0, u8:0xd9,
    u8:0xae, u8:0xa7, u8:0xbc, u8:0xb5, u8:0x8a, u8:0x83, u8:0x98, u8:0x91,
    // 60-6f
    u8:0x4d, u8:0x44, u8:0x5f, u8:0x56, u8:0x69, u8:0x60, u8:0x7b, u8:0x72,
    u8:0x05, u8:0x0c, u8:0x17, u8:0x1e, u8:0x21, u8:0x28, u8:0x33, u8:0x3a,
    // 70-7f
    u8:0xdd, u8:0xd4, u8:0xcf, u8:0xc6, u8:0xf9, u8:0xf0, u8:0xeb, u8:0xe2,
    u8:0x95, u8:0x9c, u8:0x87, u8:0x8e, u8:0xb1, u8:0xb8, u8:0xa3, u8:0xaa,
    // 80-8f
    u8:0xec, u8:0xe5, u8:0xfe, u8:0xf7, u8:0xc8, u8:0xc1, u8:0xda, u8:0xd3,
    u8:0xa4, u8:0xad, u8:0xb6, u8:0xbf, u8:0x80, u8:0x89, u8:0x92, u8:0x9b,
    // 90 - 9f
    u8:0x7c, u8:0x75, u8:0x6e, u8:0x67, u8:0x58, u8:0x51, u8:0x4a, u8:0x43,
    u8:0x34, u8:0x3d, u8:0x26, u8:0x2f, u8:0x10, u8:0x19, u8:0x02, u8:0x0b,
    // a0-af
    u8:0xd7, u8:0xde, u8:0xc5, u8:0xcc, u8:0xf3, u8:0xfa, u8:0xe1, u8:0xe8,
    u8:0x9f, u8:0x96, u8:0x8d, u8:0x84, u8:0xbb, u8:0xb2, u8:0xa9, u8:0xa0,
    // b0-bf
    u8:0x47, u8:0x4e, u8:0x55, u8:0x5c, u8:0x63, u8:0x6a, u8:0x71, u8:0x78,
    u8:0x0f, u8:0x06, u8:0x1d, u8:0x14, u8:0x2b, u8:0x22, u8:0x39, u8:0x30,
    // c0-cf
    u8:0x9a, u8:0x93, u8:0x88, u8:0x81, u8:0xbe, u8:0xb7, u8:0xac, u8:0xa5,
    u8:0xd2, u8:0xdb, u8:0xc0, u8:0xc9, u8:0xf6, u8:0xff, u8:0xe4, u8:0xed,
    // d0-df
    u8:0x0a, u8:0x03, u8:0x18, u8:0x11, u8:0x2e, u8:0x27, u8:0x3c, u8:0x35,
    u8:0x42, u8:0x4b, u8:0x50, u8:0x59, u8:0x66, u8:0x6f, u8:0x74, u8:0x7d,
    // e0-ef
    u8:0xa1, u8:0xa8, u8:0xb3, u8:0xba, u8:0x85, u8:0x8c, u8:0x97, u8:0x9e,
    u8:0xe9, u8:0xe0, u8:0xfb, u8:0xf2, u8:0xcd, u8:0xc4, u8:0xdf, u8:0xd6,
    // f0-ff
    u8:0x31, u8:0x38, u8:0x23, u8:0x2a, u8:0x15, u8:0x1c, u8:0x07, u8:0x0e,
    u8:0x79, u8:0x70, u8:0x6b, u8:0x62, u8:0x5d, u8:0x54, u8:0x4f, u8:0x46,
];
pub const GF_MUL_11_TBL = u8[256]:[
    // 00-0f
    u8:0x00, u8:0x0b, u8:0x16, u8:0x1d, u8:0x2c, u8:0x27, u8:0x3a, u8:0x31,
    u8:0x58, u8:0x53, u8:0x4e, u8:0x45, u8:0x74, u8:0x7f, u8:0x62, u8:0x69,
    // 10-1f
    u8:0xb0, u8:0xbb, u8:0xa6, u8:0xad, u8:0x9c, u8:0x97, u8:0x8a, u8:0x81,
    u8:0xe8, u8:0xe3, u8:0xfe, u8:0xf5, u8:0xc4, u8:0xcf, u8:0xd2, u8:0xd9,
    // 20-2f
    u8:0x7b, u8:0x70, u8:0x6d, u8:0x66, u8:0x57, u8:0x5c, u8:0x41, u8:0x4a,
    u8:0x23, u8:0x28, u8:0x35, u8:0x3e, u8:0x0f, u8:0x04, u8:0x19, u8:0x12,
    // 30-3f
    u8:0xcb, u8:0xc0, u8:0xdd, u8:0xd6, u8:0xe7, u8:0xec, u8:0xf1, u8:0xfa,
    u8:0x93, u8:0x98, u8:0x85, u8:0x8e, u8:0xbf, u8:0xb4, u8:0xa9, u8:0xa2,
    // 40-4f
    u8:0xf6, u8:0xfd, u8:0xe0, u8:0xeb, u8:0xda, u8:0xd1, u8:0xcc, u8:0xc7,
    u8:0xae, u8:0xa5, u8:0xb8, u8:0xb3, u8:0x82, u8:0x89, u8:0x94, u8:0x9f,
    // 50-5f
    u8:0x46, u8:0x4d, u8:0x50, u8:0x5b, u8:0x6a, u8:0x61, u8:0x7c, u8:0x77,
    u8:0x1e, u8:0x15, u8:0x08, u8:0x03, u8:0x32, u8:0x39, u8:0x24, u8:0x2f,
    // 60-6f
    u8:0x8d, u8:0x86, u8:0x9b, u8:0x90, u8:0xa1, u8:0xaa, u8:0xb7, u8:0xbc,
    u8:0xd5, u8:0xde, u8:0xc3, u8:0xc8, u8:0xf9, u8:0xf2, u8:0xef, u8:0xe4,
    // 70-7f
    u8:0x3d, u8:0x36, u8:0x2b, u8:0x20, u8:0x11, u8:0x1a, u8:0x07, u8:0x0c,
    u8:0x65, u8:0x6e, u8:0x73, u8:0x78, u8:0x49, u8:0x42, u8:0x5f, u8:0x54,
    // 80-8f
    u8:0xf7, u8:0xfc, u8:0xe1, u8:0xea, u8:0xdb, u8:0xd0, u8:0xcd, u8:0xc6,
    u8:0xaf, u8:0xa4, u8:0xb9, u8:0xb2, u8:0x83, u8:0x88, u8:0x95, u8:0x9e,
    // 90-9f
    u8:0x47, u8:0x4c, u8:0x51, u8:0x5a, u8:0x6b, u8:0x60, u8:0x7d, u8:0x76,
    u8:0x1f, u8:0x14, u8:0x09, u8:0x02, u8:0x33, u8:0x38, u8:0x25, u8:0x2e,
    // a0-af
    u8:0x8c, u8:0x87, u8:0x9a, u8:0x91, u8:0xa0, u8:0xab, u8:0xb6, u8:0xbd,
    u8:0xd4, u8:0xdf, u8:0xc2, u8:0xc9, u8:0xf8, u8:0xf3, u8:0xee, u8:0xe5,
    // b0-bf
    u8:0x3c, u8:0x37, u8:0x2a, u8:0x21, u8:0x10, u8:0x1b, u8:0x06, u8:0x0d,
    u8:0x64, u8:0x6f, u8:0x72, u8:0x79, u8:0x48, u8:0x43, u8:0x5e, u8:0x55,
    // c0-cf
    u8:0x01, u8:0x0a, u8:0x17, u8:0x1c, u8:0x2d, u8:0x26, u8:0x3b, u8:0x30,
    u8:0x59, u8:0x52, u8:0x4f, u8:0x44, u8:0x75, u8:0x7e, u8:0x63, u8:0x68,
    // d0-df
    u8:0xb1, u8:0xba, u8:0xa7, u8:0xac, u8:0x9d, u8:0x96, u8:0x8b, u8:0x80,
    u8:0xe9, u8:0xe2, u8:0xff, u8:0xf4, u8:0xc5, u8:0xce, u8:0xd3, u8:0xd8,
    // e0-ef
    u8:0x7a, u8:0x71, u8:0x6c, u8:0x67, u8:0x56, u8:0x5d, u8:0x40, u8:0x4b,
    u8:0x22, u8:0x29, u8:0x34, u8:0x3f, u8:0x0e, u8:0x05, u8:0x18, u8:0x13,
    // f0-ff
    u8:0xca, u8:0xc1, u8:0xdc, u8:0xd7, u8:0xe6, u8:0xed, u8:0xf0, u8:0xfb,
    u8:0x92, u8:0x99, u8:0x84, u8:0x8f, u8:0xbe, u8:0xb5, u8:0xa8, u8:0xa3,
];
pub const GF_MUL_13_TBL = u8[256]:[
    // 00-0f
    u8:0x00, u8:0x0d, u8:0x1a, u8:0x17, u8:0x34, u8:0x39, u8:0x2e, u8:0x23,
    u8:0x68, u8:0x65, u8:0x72, u8:0x7f, u8:0x5c, u8:0x51, u8:0x46, u8:0x4b,
    // 10-1f
    u8:0xd0, u8:0xdd, u8:0xca, u8:0xc7, u8:0xe4, u8:0xe9, u8:0xfe, u8:0xf3,
    u8:0xb8, u8:0xb5, u8:0xa2, u8:0xaf, u8:0x8c, u8:0x81, u8:0x96, u8:0x9b,
    // 20-2f
    u8:0xbb, u8:0xb6, u8:0xa1, u8:0xac, u8:0x8f, u8:0x82, u8:0x95, u8:0x98,
    u8:0xd3, u8:0xde, u8:0xc9, u8:0xc4, u8:0xe7, u8:0xea, u8:0xfd, u8:0xf0,
    // 30-3f
    u8:0x6b, u8:0x66, u8:0x71, u8:0x7c, u8:0x5f, u8:0x52, u8:0x45, u8:0x48,
    u8:0x03, u8:0x0e, u8:0x19, u8:0x14, u8:0x37, u8:0x3a, u8:0x2d, u8:0x20,
    // 40-4f
    u8:0x6d, u8:0x60, u8:0x77, u8:0x7a, u8:0x59, u8:0x54, u8:0x43, u8:0x4e,
    u8:0x05, u8:0x08, u8:0x1f, u8:0x12, u8:0x31, u8:0x3c, u8:0x2b, u8:0x26,
    // 50-5f
    u8:0xbd, u8:0xb0, u8:0xa7, u8:0xaa, u8:0x89, u8:0x84, u8:0x93, u8:0x9e,
    u8:0xd5, u8:0xd8, u8:0xcf, u8:0xc2, u8:0xe1, u8:0xec, u8:0xfb, u8:0xf6,
    // 60-6f
    u8:0xd6, u8:0xdb, u8:0xcc, u8:0xc1, u8:0xe2, u8:0xef, u8:0xf8, u8:0xf5,
    u8:0xbe, u8:0xb3, u8:0xa4, u8:0xa9, u8:0x8a, u8:0x87, u8:0x90, u8:0x9d,
    // 70-7f
    u8:0x06, u8:0x0b, u8:0x1c, u8:0x11, u8:0x32, u8:0x3f, u8:0x28, u8:0x25,
    u8:0x6e, u8:0x63, u8:0x74, u8:0x79, u8:0x5a, u8:0x57, u8:0x40, u8:0x4d,
    // 80-8f
    u8:0xda, u8:0xd7, u8:0xc0, u8:0xcd, u8:0xee, u8:0xe3, u8:0xf4, u8:0xf9,
    u8:0xb2, u8:0xbf, u8:0xa8, u8:0xa5, u8:0x86, u8:0x8b, u8:0x9c, u8:0x91,
    // 90-9f
    u8:0x0a, u8:0x07, u8:0x10, u8:0x1d, u8:0x3e, u8:0x33, u8:0x24, u8:0x29,
    u8:0x62, u8:0x6f, u8:0x78, u8:0x75, u8:0x56, u8:0x5b, u8:0x4c, u8:0x41,
    // a0-af
    u8:0x61, u8:0x6c, u8:0x7b, u8:0x76, u8:0x55, u8:0x58, u8:0x4f, u8:0x42,
    u8:0x09, u8:0x04, u8:0x13, u8:0x1e, u8:0x3d, u8:0x30, u8:0x27, u8:0x2a,
    // b0-bf
    u8:0xb1, u8:0xbc, u8:0xab, u8:0xa6, u8:0x85, u8:0x88, u8:0x9f, u8:0x92,
    u8:0xd9, u8:0xd4, u8:0xc3, u8:0xce, u8:0xed, u8:0xe0, u8:0xf7, u8:0xfa,
    // c0-cf
    u8:0xb7, u8:0xba, u8:0xad, u8:0xa0, u8:0x83, u8:0x8e, u8:0x99, u8:0x94,
    u8:0xdf, u8:0xd2, u8:0xc5, u8:0xc8, u8:0xeb, u8:0xe6, u8:0xf1, u8:0xfc,
    // d0-df
    u8:0x67, u8:0x6a, u8:0x7d, u8:0x70, u8:0x53, u8:0x5e, u8:0x49, u8:0x44,
    u8:0x0f, u8:0x02, u8:0x15, u8:0x18, u8:0x3b, u8:0x36, u8:0x21, u8:0x2c,
    // e0-ef
    u8:0x0c, u8:0x01, u8:0x16, u8:0x1b, u8:0x38, u8:0x35, u8:0x22, u8:0x2f,
    u8:0x64, u8:0x69, u8:0x7e, u8:0x73, u8:0x50, u8:0x5d, u8:0x4a, u8:0x47,
    // f0-ff
    u8:0xdc, u8:0xd1, u8:0xc6, u8:0xcb, u8:0xe8, u8:0xe5, u8:0xf2, u8:0xff,
    u8:0xb4, u8:0xb9, u8:0xae, u8:0xa3, u8:0x80, u8:0x8d, u8:0x9a, u8:0x97,
];
pub const GF_MUL_14_TBL = u8[256]:[
    // 00-0f
    u8:0x00, u8:0x0e, u8:0x1c, u8:0x12, u8:0x38, u8:0x36, u8:0x24, u8:0x2a,
    u8:0x70, u8:0x7e, u8:0x6c, u8:0x62, u8:0x48, u8:0x46, u8:0x54, u8:0x5a,
    // 10-1f
    u8:0xe0, u8:0xee, u8:0xfc, u8:0xf2, u8:0xd8, u8:0xd6, u8:0xc4, u8:0xca,
    u8:0x90, u8:0x9e, u8:0x8c, u8:0x82, u8:0xa8, u8:0xa6, u8:0xb4, u8:0xba,
    // 20-2f
    u8:0xdb, u8:0xd5, u8:0xc7, u8:0xc9, u8:0xe3, u8:0xed, u8:0xff, u8:0xf1,
    u8:0xab, u8:0xa5, u8:0xb7, u8:0xb9, u8:0x93, u8:0x9d, u8:0x8f, u8:0x81,
    // 30-3f
    u8:0x3b, u8:0x35, u8:0x27, u8:0x29, u8:0x03, u8:0x0d, u8:0x1f, u8:0x11,
    u8:0x4b, u8:0x45, u8:0x57, u8:0x59, u8:0x73, u8:0x7d, u8:0x6f, u8:0x61,
    // 40-4f
    u8:0xad, u8:0xa3, u8:0xb1, u8:0xbf, u8:0x95, u8:0x9b, u8:0x89, u8:0x87,
    u8:0xdd, u8:0xd3, u8:0xc1, u8:0xcf, u8:0xe5, u8:0xeb, u8:0xf9, u8:0xf7,
    // 50-5f
    u8:0x4d, u8:0x43, u8:0x51, u8:0x5f, u8:0x75, u8:0x7b, u8:0x69, u8:0x67,
    u8:0x3d, u8:0x33, u8:0x21, u8:0x2f, u8:0x05, u8:0x0b, u8:0x19, u8:0x17,
    // 60-6f
    u8:0x76, u8:0x78, u8:0x6a, u8:0x64, u8:0x4e, u8:0x40, u8:0x52, u8:0x5c,
    u8:0x06, u8:0x08, u8:0x1a, u8:0x14, u8:0x3e, u8:0x30, u8:0x22, u8:0x2c,
    // 70-7f
    u8:0x96, u8:0x98, u8:0x8a, u8:0x84, u8:0xae, u8:0xa0, u8:0xb2, u8:0xbc,
    u8:0xe6, u8:0xe8, u8:0xfa, u8:0xf4, u8:0xde, u8:0xd0, u8:0xc2, u8:0xcc,
    // 80-8f
    u8:0x41, u8:0x4f, u8:0x5d, u8:0x53, u8:0x79, u8:0x77, u8:0x65, u8:0x6b,
    u8:0x31, u8:0x3f, u8:0x2d, u8:0x23, u8:0x09, u8:0x07, u8:0x15, u8:0x1b,
    // 90-9f
    u8:0xa1, u8:0xaf, u8:0xbd, u8:0xb3, u8:0x99, u8:0x97, u8:0x85, u8:0x8b,
    u8:0xd1, u8:0xdf, u8:0xcd, u8:0xc3, u8:0xe9, u8:0xe7, u8:0xf5, u8:0xfb,
    // a0-af
    u8:0x9a, u8:0x94, u8:0x86, u8:0x88, u8:0xa2, u8:0xac, u8:0xbe, u8:0xb0,
    u8:0xea, u8:0xe4, u8:0xf6, u8:0xf8, u8:0xd2, u8:0xdc, u8:0xce, u8:0xc0,
    // b0-bf
    u8:0x7a, u8:0x74, u8:0x66, u8:0x68, u8:0x42, u8:0x4c, u8:0x5e, u8:0x50,
    u8:0x0a, u8:0x04, u8:0x16, u8:0x18, u8:0x32, u8:0x3c, u8:0x2e, u8:0x20,
    // c0-cf
    u8:0xec, u8:0xe2, u8:0xf0, u8:0xfe, u8:0xd4, u8:0xda, u8:0xc8, u8:0xc6,
    u8:0x9c, u8:0x92, u8:0x80, u8:0x8e, u8:0xa4, u8:0xaa, u8:0xb8, u8:0xb6,
    // d0-df
    u8:0x0c, u8:0x02, u8:0x10, u8:0x1e, u8:0x34, u8:0x3a, u8:0x28, u8:0x26,
    u8:0x7c, u8:0x72, u8:0x60, u8:0x6e, u8:0x44, u8:0x4a, u8:0x58, u8:0x56,
    // e0-ef
    u8:0x37, u8:0x39, u8:0x2b, u8:0x25, u8:0x0f, u8:0x01, u8:0x13, u8:0x1d,
    u8:0x47, u8:0x49, u8:0x5b, u8:0x55, u8:0x7f, u8:0x71, u8:0x63, u8:0x6d,
    // f0-ff
    u8:0xd7, u8:0xd9, u8:0xcb, u8:0xc5, u8:0xef, u8:0xe1, u8:0xf3, u8:0xfd,
    u8:0xa7, u8:0xa9, u8:0xbb, u8:0xb5, u8:0x9f, u8:0x91, u8:0x83, u8:0x8d,
];
fn gfmul9(input: u8) -> u8 {
    GF_MUL_9_TBL[input]
}
fn gfmul11(input: u8) -> u8 {
    GF_MUL_11_TBL[input]
}
fn gfmul13(input: u8) -> u8 {
    GF_MUL_13_TBL[input]
}
fn gfmul14(input: u8) -> u8 {
    GF_MUL_14_TBL[input]
}
pub fn inv_mix_column(col: u8[4]) -> u8[4]{
    u8[4]:[
        gfmul14(col[0]) ^ gfmul11(col[1]) ^ gfmul13(col[2]) ^ gfmul9(col[3]),
        gfmul9(col[0]) ^ gfmul14(col[1]) ^ gfmul11(col[2]) ^ gfmul13(col[3]),
        gfmul13(col[0]) ^ gfmul9(col[1]) ^ gfmul14(col[2]) ^ gfmul11(col[3]),
        gfmul11(col[0]) ^ gfmul13(col[1]) ^ gfmul9(col[2]) ^ gfmul14(col[3]),
    ]
}
fn main(message: u32) -> u32 {
    let col = inv_mix_column(u8[4]:[message[24+:u8], message[16+:u8],
                               message[8+:u8], message[0+:u8]]);
    col[0] ++ col[1] ++ col[2] ++ col[3]
}
#[test]
fn reference_vectors() {
    assert_eq(main(u32:0), u32:0);
    assert_eq(main(u32:4294967295), u32:4294967295);
    assert_eq(main(u32:3675476805), u32:849616213);
    assert_eq(main(u32:2387452348), u32:3675476805);
    assert_eq(main(u32:1), u32:151849742);
    assert_eq(main(u32:2), u32:303699484);
    assert_eq(main(u32:4), u32:607398968);
    assert_eq(main(u32:8), u32:1214797936);
    assert_eq(main(u32:16), u32:2429595872);
    assert_eq(main(u32:32), u32:1002142683);
    assert_eq(main(u32:64), u32:1986918061);
    assert_eq(main(u32:128), u32:3973773121);
    assert_eq(main(u32:256), u32:218828297);
    assert_eq(main(u32:512), u32:437656594);
    assert_eq(main(u32:1024), u32:875313188);
    assert_eq(main(u32:2048), u32:1750626376);
    assert_eq(main(u32:4096), u32:3501252752);
    assert_eq(main(u32:8192), u32:3145456443);
    assert_eq(main(u32:16384), u32:1844882806);
    assert_eq(main(u32:32768), u32:3673637356);
    assert_eq(main(u32:65536), u32:185469197);
    assert_eq(main(u32:131072), u32:370938394);
    assert_eq(main(u32:262144), u32:741876788);
    assert_eq(main(u32:524288), u32:1483753576);
    assert_eq(main(u32:1048576), u32:2967507152);
    assert_eq(main(u32:2097152), u32:2077965243);
    assert_eq(main(u32:4194304), u32:4138563181);
    assert_eq(main(u32:8388608), u32:4148292826);
    assert_eq(main(u32:16777216), u32:235474187);
    assert_eq(main(u32:33554432), u32:470948374);
    assert_eq(main(u32:67108864), u32:941896748);
    assert_eq(main(u32:134217728), u32:1883793496);
    assert_eq(main(u32:268435456), u32:3767586992);
    assert_eq(main(u32:536870912), u32:3678124923);
    assert_eq(main(u32:1073741824), u32:2910219766);
    assert_eq(main(u32:2147483648), u32:1106041591);
    assert_eq(main(u32:4106073386), u32:1174123483);
    assert_eq(main(u32:665742111), u32:1369046217);
    assert_eq(main(u32:3385795573), u32:1257118575);
    assert_eq(main(u32:438547015), u32:140977024);
    assert_eq(main(u32:4000215180), u32:172387420);
    assert_eq(main(u32:3011232584), u32:2393995268);
    assert_eq(main(u32:620952010), u32:2186704566);
    assert_eq(main(u32:613522061), u32:1580384113);
    assert_eq(main(u32:2776442533), u32:2167649373);
    assert_eq(main(u32:1411999241), u32:3837129393);
    assert_eq(main(u32:1333861420), u32:3496829991);
    assert_eq(main(u32:1285907671), u32:2572354965);
    assert_eq(main(u32:360059802), u32:819657209);
    assert_eq(main(u32:106834146), u32:1612345753);
    assert_eq(main(u32:349332607), u32:927524420);
    assert_eq(main(u32:2608043652), u32:255388960);
    assert_eq(main(u32:2544867345), u32:2504123270);
    assert_eq(main(u32:3467713424), u32:1550809789);
    assert_eq(main(u32:1369530592), u32:3019530843);
    assert_eq(main(u32:4189332692), u32:406234167);
    assert_eq(main(u32:2755230314), u32:1499563571);
    assert_eq(main(u32:4251631934), u32:1030345197);
    assert_eq(main(u32:633818144), u32:3622418697);
    assert_eq(main(u32:2306562715), u32:2804159138);
    assert_eq(main(u32:2305368195), u32:2903736959);
    assert_eq(main(u32:3763831452), u32:2423372787);
    assert_eq(main(u32:2729235539), u32:3491803094);
    assert_eq(main(u32:973348639), u32:126574316);
    assert_eq(main(u32:48932655), u32:637813505);
    assert_eq(main(u32:2860078792), u32:3653681133);
    assert_eq(main(u32:859265986), u32:2567950555);
    assert_eq(main(u32:1738549147), u32:1742197018);
    assert_eq(main(u32:1872863644), u32:3615483071);
    assert_eq(main(u32:541835044), u32:2368661946);
    assert_eq(main(u32:902938443), u32:1757659769);
    assert_eq(main(u32:876371868), u32:1518714024);
    assert_eq(main(u32:1024507992), u32:3573176515);
    assert_eq(main(u32:1619558812), u32:517344819);
    assert_eq(main(u32:3712382137), u32:2988685168);
    assert_eq(main(u32:2551555674), u32:3046861110);
    assert_eq(main(u32:2756621848), u32:1907682154);
    assert_eq(main(u32:2632294776), u32:1308109630);
    assert_eq(main(u32:3443143007), u32:3634236882);
    assert_eq(main(u32:2039549143), u32:3439582755);
    assert_eq(main(u32:2783481895), u32:2153929282);
    assert_eq(main(u32:4222442277), u32:2453627623);
    assert_eq(main(u32:2094007884), u32:1538717437);
    assert_eq(main(u32:1140243579), u32:749680582);
    assert_eq(main(u32:1723003964), u32:1473052026);
    assert_eq(main(u32:548781853), u32:3483582053);
    assert_eq(main(u32:4237580912), u32:3872048298);
    assert_eq(main(u32:3507120269), u32:2066857674);
    assert_eq(main(u32:2739816896), u32:2384964705);
    assert_eq(main(u32:3425416470), u32:3031057695);
    assert_eq(main(u32:3103315425), u32:1849682894);
    assert_eq(main(u32:4189253769), u32:4066615100);
    assert_eq(main(u32:1200550773), u32:699663313);
    assert_eq(main(u32:2670608084), u32:3783194162);
    assert_eq(main(u32:1250007538), u32:1907489177);
    assert_eq(main(u32:2785937364), u32:3520562939);
    assert_eq(main(u32:1081290447), u32:2635549716);
    assert_eq(main(u32:2810448485), u32:2033208393);
    assert_eq(main(u32:232551720), u32:3488134175);
    assert_eq(main(u32:2822424440), u32:1855347598);
    assert_eq(main(u32:3586762131), u32:1459843853);
    assert_eq(main(u32:2723348352), u32:2918053178);
    assert_eq(main(u32:404285511), u32:1428480062);
    assert_eq(main(u32:3997245780), u32:3934620223);
    assert_eq(main(u32:3412832392), u32:1397949339);
    assert_eq(main(u32:2660333778), u32:3484776615);
    assert_eq(main(u32:4088045916), u32:3787120671);
    assert_eq(main(u32:462158183), u32:4220257660);
    assert_eq(main(u32:2464949660), u32:555418622);
    assert_eq(main(u32:726494590), u32:338802920);
    assert_eq(main(u32:433705599), u32:2873735733);
    assert_eq(main(u32:122059724), u32:1764090456);
    assert_eq(main(u32:944302056), u32:588317263);
    assert_eq(main(u32:1552802484), u32:4167324488);
    assert_eq(main(u32:524819262), u32:1860341360);
    assert_eq(main(u32:2855317983), u32:4239201457);
    assert_eq(main(u32:2211458626), u32:2073405561);
    assert_eq(main(u32:3029730105), u32:3270853994);
    assert_eq(main(u32:50391872), u32:390706242);
    assert_eq(main(u32:3719326945), u32:1424834151);
    assert_eq(main(u32:3178514397), u32:209539186);
    assert_eq(main(u32:1625333514), u32:388416230);
    assert_eq(main(u32:2890738453), u32:579272826);
    assert_eq(main(u32:3627618354), u32:2378618960);
    assert_eq(main(u32:3496825869), u32:302073266);
    assert_eq(main(u32:4050562680), u32:2224703774);
    assert_eq(main(u32:2740179393), u32:714310618);
    assert_eq(main(u32:1684361024), u32:3034285026);
    assert_eq(main(u32:2819035498), u32:296360820);
    assert_eq(main(u32:271245753), u32:3531794389);
    assert_eq(main(u32:692281646), u32:3502166681);
    assert_eq(main(u32:3706552161), u32:1217967434);
    assert_eq(main(u32:354273458), u32:2481564322);
    assert_eq(main(u32:3716008621), u32:2143354245);
    assert_eq(main(u32:3261745342), u32:264976803);
    assert_eq(main(u32:3642207390), u32:3426048607);
    assert_eq(main(u32:3518955563), u32:1072129273);
    assert_eq(main(u32:2198552331), u32:1699265067);
    assert_eq(main(u32:3012773752), u32:3913687955);
    assert_eq(main(u32:2857090350), u32:3774616445);
    assert_eq(main(u32:3372049614), u32:789816837);
    assert_eq(main(u32:2141145332), u32:4061625796);
    assert_eq(main(u32:2868213954), u32:4255448642);
    assert_eq(main(u32:2782763171), u32:3436803873);
    assert_eq(main(u32:2790808189), u32:3615719951);
    assert_eq(main(u32:773083449), u32:1239323223);
    assert_eq(main(u32:11244417), u32:829803318);
    assert_eq(main(u32:1377291645), u32:2383929484);
    assert_eq(main(u32:2111636331), u32:390521467);
    assert_eq(main(u32:1388020442), u32:3088584960);
    assert_eq(main(u32:1641954880), u32:4040701663);
    assert_eq(main(u32:3696351704), u32:1237864258);
    assert_eq(main(u32:3558894337), u32:4012930870);
    assert_eq(main(u32:2681541409), u32:2552947758);
    assert_eq(main(u32:641033703), u32:1652889710);
    assert_eq(main(u32:382036726), u32:1095607264);
    assert_eq(main(u32:3981446008), u32:3718429709);
    assert_eq(main(u32:3672731437), u32:2316819761);
    assert_eq(main(u32:246479435), u32:3817998711);
    assert_eq(main(u32:2496103748), u32:404174507);
    assert_eq(main(u32:1099126142), u32:1846391609);
    assert_eq(main(u32:2511734198), u32:3652678284);
    assert_eq(main(u32:2379593382), u32:4026156057);
    assert_eq(main(u32:3719886116), u32:3557265384);
}
