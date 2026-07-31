/*
 * Ranger_frame_codec.h
 *
 *  Created on: 22 juin 2023
 *      Author: Cassandre
 */

#ifndef RANGER_FRAME_CODEC_H_
#define RANGER_FRAME_CODEC_H_

#include <stdint.h>
#ifndef STANDALONE_FRAME_COMPILATION_FOR_TESTS
#include "Ranger.h"
#endif

// Options flags
#define FLAGS_R_TX_PWR_BIT  (0x01)
#define FLAGS_R_ACK_D_BIT   (0x02)
#define FLAGS_R_DATA_D_BIT  (0x04)
#define FLAGS_R_SCIENCE_BIT (0x08)
#define FLAGS_C_POS_BIT     (0x10)
#define FLAGS_C_SCIENCE_BIT (0x20)
#define FLAGS_C_TX_TS_BIT      (0x40)

typedef struct RangerHeaderStruct_t_t {
#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
        uint8_t protocol = 0;
#else
        Ranger::protocols_e protocol = Ranger::PROTOCOL_UNDEF;
#endif
        uint16_t            protocolSeqnum = -1;
        uint8_t             frameType = 0;
        bool                R_TX_PWR = false;
        bool                R_ACK_DELAY = false;
        bool                R_DATA_DELAY = false;
        bool                R_SCIENCE = false;
        bool                C_POS = false;
        bool                C_SCIENCE = false;
        bool                C_TX_TS = false;
        uint8_t             TX_PWR_value = 0;
        uint8_t             ACK_DELAY_value = 0;
        uint8_t             DATA_DELAY_value = 0;
        int8_t              voltage = 0;
        int16_t             temperature = 0;
        float               RSSI_start = 0;
        float               FP_POWER_start = 0;
        float               PA_POWER_start = 0;
        uint8_t             *position = nullptr;
        uint8_t             position_size = 0;
        uint64_t            tx_ts;
}RangerHeaderStruct_t;

int encode(const RangerHeaderStruct_t *header, uint8_t *buf, int bufSize);
int decode(RangerHeaderStruct_t *header, const uint8_t *buf, int validDataSize);
int rangerHeaderSize(const uint8_t *buf, int validDataSize);
/*replaceTXTSField : rewrites a raw frame at position buf with new value as field tx_ts.
 * DOES NOTHING IF C_TX_TS IS NOT SET IN THE ORIGINAL FRAME*/
void replaceTXTSField(Ranger::ts_t tx_ts, uint8_t *buf, int validDataSize);
bool compare(const RangerHeaderStruct_t *h1, const RangerHeaderStruct_t *h2);
#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
void print(RangerHeaderStruct_t *header, char* sep);
#endif

int encode8(uint8_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode8(int8_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode16(uint16_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode16(int16_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode32(uint32_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode32(int32_t data, int byteOffset, uint8_t *buf, int bufSize);
int encode32(float data, int byteOffset, uint8_t *buf, int bufSize);
int encode40(uint64_t data, int byteOffset, uint8_t *buf, int bufSize);

int decode8u(uint8_t &val, int byteOffset, const uint8_t *buf, int bufSize);
int encode8s(int8_t  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode16u(uint16_t  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode16s(int16_t  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode32u(uint32_t  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode32s(int32_t  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode32f(float  &val, int byteOffset, const uint8_t *buf, int bufSize);
int decode40u(uint64_t  &val, int byteOffset, const uint8_t *buf, int bufSize);


#endif /* RANGER_FRAME_CODEC_H_ */
