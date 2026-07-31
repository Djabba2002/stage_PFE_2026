/*         DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE
                   Version 2, December 2004

Everyone is permitted to copy and distribute verbatim or modified
copies of this license document, and changing it is allowed as long
as the name is changed.

           DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE
  TERMS AND CONDITIONS FOR COPYING, DISTRIBUTION AND MODIFICATION

 0. You just DO WHAT THE FUCK YOU WANT TO.*/

#include <nrf52.h>
#include <DWM100x_id.h>


// CPUID_LEN == 8 is specific for DWM100x series.
#ifndef CPUID_LEN
#define CPUID_LEN 8 
#endif

uint64_t getDwMacAddrUint64(){
  return ( (NRF_FICR->DEVICEADDR[1] & 0xFFFF) * 0x100000000)  | NRF_FICR->DEVICEADDR[0];
}

uint64_t getNrfCpuIdUint64(){
  return ((uint64_t)(NRF_FICR->DEVICEID[1]) << 32) | (NRF_FICR->DEVICEID[1]);
}

void cpuid_get(uint8_t id[8]){  // made to match iot-lab tools
  memcpy(id, (void *)NRF_FICR->DEVICEID, 8);
}

int toNodeID(uint64_t dwMacAddr){
  int myAddress;
  switch ( dwMacAddr )
  {
  
    // yahu
    case 0xF6ED7BC7C8DA: myAddress = 42; break; // temporary value until proper registration
    case 0x9DCD62A94C86: myAddress = 43; break; // temporary value until proper registration
    case 0x44AB30CB4B95: myAddress = 44; break; // temporary value until proper registration
    case 0xE0A5ADA619DF: myAddress = 45; break; // temporary value until proper registration
    case 0xA798E402A122: myAddress = 46; break; // temporary value until proper registration
    case 0x6D205A9D2CCE: myAddress = 47; break; 
    case 0x5B8235F1A0B3: myAddress = 48; break; 
    case 0x19B3BBDEB7C0: myAddress = 49; break; 
    case 0xF568634C5BFD: myAddress = 50; break; 
    case 0x0A7573BCDB71: myAddress = 51; break; 
    case 0xD543E490FB4A: myAddress = 52; break; 
    case 0x1E2F7DD8DE8A: myAddress = 53; break; 
    case 0xECAB2E75FAB8: myAddress = 54; break; 
    case 0x34EAD282AA1A: myAddress = 55; break; 
    case 0x9DD93DC2AAB8: myAddress = 56; break; 
    
    // DWM1001
    case 0xbd52582b4543: myAddress = 100; break; // 100
    case 0x5fe1013ae4c3: myAddress = 101; break; // 101
    case 0x8ce627393b5c: myAddress = 102; break; // 102
    case 0x14eac0ab0d9d: myAddress = 103; break; // 103
    case 0x349bbcb0aabd: myAddress = 104; break; // 104
    case 0x9bc4bae559fc: myAddress = 105; break; // 105
    case 0x584201108686: myAddress = 106; break; // 106
    case 0xa872f9d6b996: myAddress = 107; break; // 107
    case 0x83659124cdd6: myAddress = 108; break; // 108
    //case 0xf809be495edd: myAddress = 109; break; // 109 old dwm1001-dev with Decaduino init failed
    case 0xE9F54EEA70AD: myAddress = 109; break; // 109
    case 0xa93050af01b5: myAddress = 110; break; // 110
    case 0xacf71c29add6: myAddress = 111; break; // 111
    case 0x49379bde4411: myAddress = 115; break; // 115
    case 0xc0b8a1af863a: myAddress = 117; break; // 117
    case 0xEA372DD4CD8E: myAddress = 116; break; // 116
    case 0xb1f763fac473: myAddress = 118; break; // 118
    case 0x03e429789c24: myAddress = 119; break; // 119

    //DWM1003
    case 0x3A0F4FFB7F47: myAddress = 120; break; // 120
    // 121 (lend to F.S.)
    case 0xC366D077E368: myAddress = 122; break; // 122
    case 0x46B41FB54440: myAddress = 123; break; // 123
    case 0x2D2EF8EDA909: myAddress = 124; break; // 124
    case 0x96E98EDEDAD3: myAddress = 125; break; // 125
    case 0xA16785817229: myAddress = 126; break; // 126
    case 0x5934D46CDBB8: myAddress = 127; break; // 127
    case 0x427D78B058D4: myAddress = 128; break; // 128
    case 0xC3FB7EAEB0DD: myAddress = 129; break; // 129
    case 0x98593C30F0D6: myAddress = 130; break; // 130
    case 0x951308EF617F: myAddress = 131; break; // 131
    case 0x0EAB7950C557: myAddress = 132; break; // 132
    case 0xEA5E748F9C90: myAddress = 133; break; // 133
    case 0xAB8D6B3165C4: myAddress = 134; break; // 134
    case 0x3AE9F399E584: myAddress = 135; break; // 135
    case 0x2E8080DE8B36: myAddress = 136; break; // 136
    case 0xA95354866845: myAddress = 137; break; // 137
    case 0x5FEE165C39E5: myAddress = 138; break; // 138
    case 0xAAC48925F165: myAddress = 139; break; // 139
    // 140 (in use when labeling)
    case 0x16F57DCFCDE4: myAddress = 141; break; // 141

    // DWM1001
    case 0xc78adfe8c818: myAddress = 142; break; // 142
    case 0x2bcb17af5e71: myAddress = 143; break; // 143
    case 0x67ae2c99f3d5: myAddress = 144; break; // 144
    case 0x23f28aa6aa4e: myAddress = 145; break; // 145
    case 0x5388fb866553: myAddress = 146; break; // 146
    case 0x9dbae75ee553: myAddress = 147; break; // 147
    case 0xd9bcb2237c12: myAddress = 148; break; // 148
    case 0xce7f589baeeb: myAddress = 149; break; // 149
    case 0x988610994ea3: myAddress = 150; break; // 150
    case 0x46cf48102b52: myAddress = 151; break; // 151
    case 0x6ff55426ba69: myAddress = 152; break; // 152
    case 0xbfea8acf8003: myAddress = 153; break; // 153

    case 0x8424069f08e1: myAddress = 154; break; // 154
//    case 0x728AE3438DA9: myAddress = 155; break; // 155
    case 0x872C63EB6FB4: myAddress = 156; break; // 156
//    case 0xD63786F46C5F: myAddress = 157; break; // 157
    case 0x156F2EC42479: myAddress = 158; break; // 158
    case 0x8488116328EE: myAddress = 159; break; // 159
//    case 0xE3224171D06A: myAddress = 160; break; // 160
    case 0xD20C15BD912B: myAddress = 161; break; // 161
//    case 0xF4D489C346E2: myAddress = 162; break; // 162
    case 0xCA706716549E: myAddress = 163; break; // 163
    case 0x6E34A19E732D: myAddress = 164; break; // 164
    case 0x5AEC0DFB6991: myAddress = 165; break; // 165
    
    case 0x52B663BB8E02: myAddress = 166; break; // 166
    case 0xF068E473DDFD: myAddress = 167; break; // 167
    case 0xC09D53FAF820: myAddress = 168; break; // 168
    case 0xFCC31F3BE616: myAddress = 169; break; // 169
    case 0xACEE906D59A9: myAddress = 170; break; // 170
    case 0xE91C1B6E5298: myAddress = 171; break; // 171
    case 0x8848DD50B0CB: myAddress = 172; break; // 172
    case 0x48F2E998F805: myAddress = 173; break; // 173
    case 0x5B4E15CEF41C: myAddress = 174; break; // 174
    case 0x9F6A23CA1CFB: myAddress = 175; break; // 175
    case 0xF5CD334C95F0: myAddress = 176; break; // 176
    case 0x51A4C8E64256: myAddress = 177; break; // 177
    case 0xB42C295916E6: myAddress = 178; break; // 178
    case 0x71E730C5F548: myAddress = 179; break; // 179
    case 0x61103434B760: myAddress = 180; break; // 180
    case 0xFE4059288905: myAddress = 181; break; // 181
    case 0xC4F706075F4A: myAddress = 182; break; // 182
    case 0x919F429A0EA9: myAddress = 183; break; // 183
    case 0x9B7C091BAEF5: myAddress = 184; break; // 184
    case 0x9D6F24C6AD47: myAddress = 185; break; // 185
    case 0xEDD419EAF781: myAddress = 186; break; // 186
    case 0x0C772A750D28: myAddress = 187; break; // 187
    case 0x4ABC74B87D7B: myAddress = 188; break; // 188
    case 0x525930679326: myAddress = 189; break; // 189
    case 0xE7BD3C2C51B3: myAddress = 190; break; // 190
    case 0x9F9781F103D2: myAddress = 191; break; // 191
    case 0xE5F85E2878F1: myAddress = 192; break; // 192
    case 0x649DCCE98BC9: myAddress = 193; break; // 193
    case 0x787834CB7558: myAddress = 194; break; // 194
    case 0xF68E6BC24518: myAddress = 195; break; // 195
    case 0xB48B640DD4EC: myAddress = 196; break; // 196
    case 0xD07E050150F3: myAddress = 197; break; // 197
    case 0x942F093DF57A: myAddress = 198; break; // 198 (module in beacon for François Spies)
    case 0x743950A66DDF: myAddress = 199; break; // 199
    case 0x93B6D8C2C14D: myAddress = 200; break; // 200
    
    //New DWM1001 DecaDev nodes in a nice white plastic case
    case 0x83693FD99C91: myAddress = 250; break; // 250
    case 0x09EFAF90780E: myAddress = 251; break; // 251
    case 0x6E147436E61F: myAddress = 252; break; // 252
    case 0x644A88B4C922: myAddress = 253; break; // 253
    case 0x3EF38F378CE7: myAddress = 254; break; // 254
    case 0x8F8F4A3F637B: myAddress = 255; break; // 255
    case 0xF774229E187C: myAddress = 256; break; // 256
    case 0xA95FA692F354: myAddress = 257; break; // 257
    case 0x95AECA2C4B39: myAddress = 258; break; // 258
    case 0x176E71D26CF2: myAddress = 259; break; // 259
    case 0xF91E6487F93E: myAddress = 260; break; // 260
    case 0xF4E359F63138: myAddress = 261; break; // 261
    case 0x64EAE2594114: myAddress = 262; break; // 262 (iSerial USB 000760115573)
    case 0xBE1285E507E5: myAddress = 263; break; // 263 (iSerial USB 000760115264)
    case 0xFCF7F1D4B89E: myAddress = 264; break; // 264 (iSerial USB 000760115548)
    case 0xC4FD339715B1: myAddress = 265; break; // 265 (iSerial USB 000760115334)
    case 0x46829B362756: myAddress = 266; break; // 266 (iSerial USB 000760115480)
    case 0x5D30DF1F2824: myAddress = 267; break; // 267 (iSerial USB 000760115554)
    case 0x4A5D7BF75E15: myAddress = 268; break; // 268 (iSerial USB 000760115572)
    case 0x20F633DC8AD7: myAddress = 269; break; // 269 (iSerial USB 000760115528)
    case 0x2FB03C2560AB: myAddress = 270; break; // 270 (iSerial USB 000760115347)
    case 0x8962DF6671C9: myAddress = 271; break; // 271 (iSerial USB 000760115418)
    case 0x37DADE4FDA82: myAddress = 272; break; // 272 (iSerial USB 000760115526)
    case 0xEE235439F935: myAddress = 273; break; // 273 (iSerial USB 000760115422)
    case 0x86A2C290E5CD: myAddress = 274; break; // 274 (module GIM)
    case 0xC38D87518F3D: myAddress = 275; break; // 275 (module GIM)
    case 0xBD75C8AB25D6: myAddress = 276; break; // 276 (module GIM)
    case 0x98EEE14C030D: myAddress = 277; break; // 277 (module GIM)
    case 0x4F7987E076A9: myAddress = 278; break; // 278 (module GIM)
    case 0x34BC8CF0BB5C: myAddress = 279; break; // 279 (module GIM)
    case 0x3FAF33EE0C53: myAddress = 280; break; // 280 (module GIM)
    case 0x90B84063663D: myAddress = 281; break; // 281 (module GIM)
    case 0x4D7AD7196E97: myAddress = 282; break; // 282 (module GIM)
    case 0x70C01C81E9AD: myAddress = 283; break; // 283 (module GIM)
    case 0xFE64451F2527: myAddress = 284; break; // 284 (module GIM)
    case 0xE8A8B9E2D233: myAddress = 285; break; // 285 (module GIM)
    case 0x45EE0F5B2009: myAddress = 286; break; 
    case 0x6EB64EA86AE4: myAddress = 287; break; 
    case 0x7A607CACE24B: myAddress = 288; break; 
    // 288 (module GIM)
    // 289 (module GIM)
    // 290 (module GIM)
    // 291 (module GIM)
    // 292 (module GIM)
    // 293 (module GIM)
    // 294 (module GIM)
    // 295 (module GIM)
    // 296 (module GIM)
    // 297 (module GIM)
    // 298 (module GIM)
    // 299 (module GIM)
    
    // Nomi    
    case 0x8886940A5759: myAddress = 300; break; // 300
    case 0x41DE85A727AA: myAddress = 301; break; // 301
    case 0x56C732F906D3: myAddress = 302; break; // 302
    case 0x1981FD0A02B4: myAddress = 303; break; // 303
    case 0xBB6656320B3E: myAddress = 304; break; // 304
    case 0xDE914D36EEA8: myAddress = 305; break; // 305
    case 0x94A0CC1560DF: myAddress = 306; break; // 306
    case 0x271A2DF8F125: myAddress = 307; break; // 307


    case 0x90DE752F173C: myAddress = 310; break; // 310
    case 0xE405DB0E91F1: myAddress = 311; break; // 311
    case 0xE2811CD08CC2: myAddress = 312; break; // 312
    case 0xEBB9E5CA55B6: myAddress = 313; break; // 313
    case 0xAF66D475C352: myAddress = 314; break; // 314
    case 0xD2930659EFE8: myAddress = 315; break; // 315
    case 0xF43E6AB622CD: myAddress = 316; break; // 316
    case 0x3C7DCA4803E7: myAddress = 317; break; // 317
    case 0xBC41327CF45F: myAddress = 318; break; // 318
    case 0x45A4036B379E: myAddress = 319; break; // 319
    case 0x0F0533630784: myAddress = 320; break; // 320
    case 0x17A41ABB4D3F: myAddress = 321; break; // 321
    case 0x1EB02C03EE84: myAddress = 322; break; // 322
    case 0x602F846F8C9B: myAddress = 323; break; // 323
    case 0xEED56D22BE34: myAddress = 324; break; // 324
    case 0x4871E3580785: myAddress = 325; break; // 325
    case 0x3E69E33CAAAD: myAddress = 326; break; // 326
    case 0x02DA045F1CB9: myAddress = 327; break; // 327
    case 0x42C257CCF033: myAddress = 328; break; // 328
    case 0x508B7CC35072: myAddress = 329; break; // 329
    case 0x0529E4337F0E: myAddress = 330; break; // 330
    case 0xCB3CECB58518: myAddress = 331; break; // 331
    case 0x3E1E06B3A274: myAddress = 332; break; // 332
    case 0x325D0328142F: myAddress = 333; break; // 333
    case 0x02DC37ED8197: myAddress = 334; break; // 334
    case 0x250EBFEBE09B: myAddress = 335; break; // 335
    case 0xD039C83957FD: myAddress = 336; break; // 336
    case 0x5448AF9ABE36: myAddress = 337; break; // 337
    case 0xBBABC1573C68: myAddress = 338; break; // 338
    case 0x869C596F508E: myAddress = 339; break; // 339
    case 0x59B3A1C33089: myAddress = 340; break; // 340
    case 0x14A767144C1A: myAddress = 341; break; // 341
    case 0x0D0E32AC36F2: myAddress = 342; break; // 342
    case 0xAF49901F4848: myAddress = 343; break; // 343
    case 0xB851EA767F3F: myAddress = 344; break; // 344
    case 0xDF62DA5C1AB1: myAddress = 345; break; // 345
    case 0x3DE6D35977FD: myAddress = 346; break; // 346
    case 0x203CE6B28E17: myAddress = 347; break; // 347
    case 0xE51671266A4A: myAddress = 348; break; // 348
    case 0xA307DEC5F9CD: myAddress = 349; break; // 349
    case 0x7A9337CA62DE: myAddress = 350; break; // 350
    case 0x8E9921E3A12E: myAddress = 351; break; // 351
    case 0xDF573CCADC70: myAddress = 352; break; // 352
    case 0x6F1B97562EDA: myAddress = 353; break; // 353
    case 0x4ABD12B84AE7: myAddress = 354; break; // 354 Decawave
    case 0xE5BDE3BC5307: myAddress = 355; break; // 355
    case 0x6D7820B1692E: myAddress = 356; break; // 356
    case 0x444F177F316D: myAddress = 357; break; // 357
    case 0xBAE74C92B1CD: myAddress = 358; break; // 358
    case 0xED6F19AD50CE: myAddress = 359; break; // 359
    case 0x2E90ECCEDD4E: myAddress = 360; break; // 360
    case 0xAE4AB54EA55F: myAddress = 361; break; // 361
    case 0x68EE7851780E: myAddress = 362; break; // 362
    
    // DWM1001 reference nodes
    case 0x592D68969680: myAddress = 400; break; 
    case 0xDD8E0914F53E: myAddress = 401; break; 
    case 0x186B10505AC4: myAddress = 402; break; 
    case 0x37FB7CA6A629: myAddress = 403; break; 
    
    
    // DWM1001 iot-lab devtoulouse
    case 0xD63786F46C5F : myAddress = 501; break;
    case 0xF4D489C346E2 : myAddress = 502; break;
    case 0xDE6134457B89 : myAddress = 503; break;
    case 0x81D6D40A6B71 : myAddress = 504; break;
    case 0x824E7FFCAFA0 : myAddress = 505; break;
    case 0x5233219B813E : myAddress = 506; break;
    case 0x7BF38D9B90FA : myAddress = 507; break;
    case 0x7BDE14489B2A : myAddress = 508; break;
    case 0x728AE3438DA9 : myAddress = 509; break;
    case 0xE3224171D06A : myAddress = 510; break;
    


    default : myAddress = 0;
  }
  return myAddress;
}

uint16_t toIotlabID(uint8_t *idTab){
    return (idTab[CPUID_LEN - 4] | (idTab[CPUID_LEN - 2] << 7)) << 8 | idTab[CPUID_LEN - 3 ];
}

uint16_t toIotlabIDUint64(uint64_t cpuid){
    uint8_t *idTab = &cpuid;
    return toIotlabID(idTab);
}


int getNodeID(){
  return toNodeID(getDwMacAddrUint64());
}


uint16_t getIotlabID(){
  uint8_t idTab[8];
  cpuid_get(idTab);
  return toIotlabID(idTab);
}
