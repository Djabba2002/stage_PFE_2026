/*
 * Ranger_frame_encoder.cpp
 *
 *  Created on: 22 juin 2023
 *      Author: Cassandre
 */


#include "Ranger_frame_codec.h"

#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
#include <stdio.h>
#endif

int encode8(uint8_t data, int byteOffset, uint8_t *buf, int bufSize) {
    if ( byteOffset >= bufSize ) return 0; // do not write the data if there is not enough space
    buf[byteOffset] = data;
    return 1;
}

int encode8(int8_t data, int byteOffset, uint8_t *buf, int bufSize) {
    return encode8((uint8_t)data, byteOffset, buf, bufSize);
}

int encode16(uint16_t data, int byteOffset, uint8_t *buf, int bufSize) {
    if ( byteOffset + 2 > bufSize ) return 0; // do not write the data if there is not enough space
    buf[byteOffset] = data >> 8;
    buf[byteOffset + 1] = data;
    return 2;
}

int encode16(int16_t data, int byteOffset, uint8_t *buf, int bufSize) {
    return encode16((uint16_t)data, byteOffset, buf, bufSize);
}

int encode32(uint32_t data, int byteOffset, uint8_t *buf, int bufSize) {
    if ( byteOffset + 4 > bufSize ) return 0; // do not write the data if there is not enough space
    buf[byteOffset] = data >> 24;
    buf[byteOffset + 1] = data >> 16;
    buf[byteOffset + 2] = data >> 8;
    buf[byteOffset + 3] = data;
    return 4;
}

int encode32(int32_t data, int byteOffset, uint8_t *buf, int bufSize) {
    return encode32((uint32_t)data, byteOffset, buf, bufSize);
}

int encode32(float data, int byteOffset, uint8_t *buf, int bufSize) {
    uint32_t *tempVal = (uint32_t *)&data;
    return encode32(*tempVal, byteOffset, buf, bufSize);
}

int encode40(uint64_t data, int byteOffset, uint8_t *buf, int bufSize) {
    if ( byteOffset + 5 > bufSize ) return 0; // do not write the data if there is not enough space
    buf[byteOffset] = data >> 32;
    buf[byteOffset + 1] = data >> 24;
    buf[byteOffset + 2] = data >> 16;
    buf[byteOffset + 3] = data >> 8;
    buf[byteOffset + 4] = data;
    return 5;
}

int decode8u(uint8_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    if ( byteOffset >= bufSize ) return 0; // do not read the data if there is not enough space
    val = buf[byteOffset];
    return 1;

}

int decode8s(int8_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    return decode8u((uint8_t&)val, byteOffset, buf, bufSize);
}

int decode16u(uint16_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    if ( byteOffset + 2 > bufSize ) return 0; // do not read the data if there is not enough space
    val = buf[byteOffset] << 8 | buf[byteOffset + 1];
    return 2;
}

int decode16s(int16_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    return decode16u((uint16_t&)val, byteOffset, buf, bufSize);
}

int decode32u(uint32_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    if ( byteOffset + 4 > bufSize ) return 0; // do not read the data if there is not enough space
    val = buf[byteOffset] << 24 | buf[byteOffset + 1] << 16 | buf[byteOffset + 2] << 8 | buf[byteOffset + 3];
    return 4;
}

int decode32s(int32_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    return decode32u((uint32_t&) val, byteOffset, buf, bufSize);
}

int decode32f(float &val, int byteOffset, const uint8_t *buf, int bufSize) {
    return decode32u((uint32_t &)val, byteOffset, buf, bufSize);
}

int decode40u(uint64_t &val, int byteOffset, const uint8_t *buf, int bufSize) {
    if ( byteOffset + 5 > bufSize ) return 0; // do not read the data if there is not enough space
    val = buf[byteOffset];
    val = val << 8 | buf[byteOffset + 1];
    val = val << 8 | buf[byteOffset + 2];
    val = val << 8 | buf[byteOffset + 3];
    val = val << 8 | buf[byteOffset + 4];
    return 5;
}


int encode(const RangerHeaderStruct_t *header, uint8_t *buf, int bufSize){
    int head = 0;
    head += encode8((uint8_t)header->protocol, head, buf, bufSize);
    head += encode16((uint16_t)header->protocolSeqnum, head, buf, bufSize);
    head += encode8((uint8_t)header->frameType, head, buf, bufSize);
    uint8_t opts = 0;
    if (header->R_TX_PWR) opts |= FLAGS_R_TX_PWR_BIT;
    if (header->R_ACK_DELAY) opts |= FLAGS_R_ACK_D_BIT;
    if (header->R_DATA_DELAY) opts |= FLAGS_R_DATA_D_BIT;
    if (header->R_SCIENCE) opts |= FLAGS_R_SCIENCE_BIT;
    if (header->C_SCIENCE) opts |= FLAGS_C_SCIENCE_BIT;
    if (header->C_POS) opts |= FLAGS_C_POS_BIT;
    if (header->C_TX_TS) opts |= FLAGS_C_TX_TS_BIT;
    head += encode8(opts, head, buf, bufSize);
    if (header->R_TX_PWR) head += encode8(header->TX_PWR_value, head, buf, bufSize);
    if (header->R_ACK_DELAY) head += encode8(header->ACK_DELAY_value, head, buf, bufSize);
    if (header->R_DATA_DELAY) head += encode8(header->DATA_DELAY_value, head, buf, bufSize);
    if (header->C_POS){
        uint8_t posSize = 0;
        if ( header->position ) posSize = header->position_size;
        if ( header->position ) head += encode8(posSize, head, buf, bufSize);
    }

    if (header->C_SCIENCE) {
        head += encode8(header->voltage, head, buf, bufSize);
        head += encode16(header->temperature, head, buf, bufSize);
        head += encode32(header->RSSI_start, head, buf, bufSize);
        head += encode32(header->FP_POWER_start, head, buf, bufSize);
        head += encode32(header->PA_POWER_start, head, buf, bufSize);
    }
    if (header->C_POS && header->position != nullptr) {
        for (int ii=0; ii < header->position_size; ii++){
            head += encode8(header->position[ii], head, buf, bufSize);
        }
    }
    if (header->C_TX_TS) {
        head += encode40(header->tx_ts, head, buf, bufSize);
    }
    return head;
}

int decode(RangerHeaderStruct_t *header, const uint8_t *buf, int validDataSize){
    int head = 0;
    head += decode8u((uint8_t&)header->protocol, head, buf, validDataSize);
    head += decode16u(header->protocolSeqnum, head, buf, validDataSize);
    head += decode8u(header->frameType, head, buf, validDataSize);
    uint8_t opts = 0;
    head += decode8u(opts, head, buf, validDataSize);
    header->R_TX_PWR = opts & FLAGS_R_TX_PWR_BIT;
    header->R_ACK_DELAY = opts & FLAGS_R_ACK_D_BIT;
    header->R_DATA_DELAY = opts & FLAGS_R_DATA_D_BIT;
    header->R_SCIENCE = opts & FLAGS_R_SCIENCE_BIT;
    header->C_SCIENCE = opts & FLAGS_C_SCIENCE_BIT;
    header->C_POS = opts & FLAGS_C_POS_BIT;
    header->C_TX_TS= opts & FLAGS_C_TX_TS_BIT;
    if (header->R_TX_PWR) head += decode8u(header->TX_PWR_value, head, buf, validDataSize);
    if (header->R_ACK_DELAY) head += decode8u(header->ACK_DELAY_value, head, buf, validDataSize);
    if (header->R_DATA_DELAY) head += decode8u(header->DATA_DELAY_value, head, buf, validDataSize);
    uint8_t received_pos_size;
    if (header->C_POS) head += decode8u(received_pos_size, head, buf, validDataSize);
    if (header->C_SCIENCE) {
        head += decode8s(header->voltage, head, buf, validDataSize);
        head += decode16s(header->temperature, head, buf, validDataSize);
        head += decode32f(header->RSSI_start, head, buf, validDataSize);
        head += decode32f(header->FP_POWER_start, head, buf, validDataSize);
        head += decode32f(header->PA_POWER_start, head, buf, validDataSize);
    }
    if (header->C_POS && header->position != nullptr) {
        int ii;
        for (ii=0; ii < header->position_size && ii < received_pos_size; ii++){
            head += decode8u(header->position[ii], head, buf, validDataSize);
        }
        header->position_size = ii;
    }
    if (header->C_TX_TS) {
        head += decode40u(header->tx_ts, head, buf, validDataSize);
    }
    return head;
}
int rangerHeaderSize(const uint8_t *buf, int validDataSize){
    int head = 0;
    head += sizeof(((RangerHeaderStruct_t *)0)->protocol);
    head += sizeof(((RangerHeaderStruct_t *)0)->protocolSeqnum);
    head += sizeof(((RangerHeaderStruct_t *)0)->frameType);
    uint8_t opts = 0;
    head += decode8u(opts, head, buf, validDataSize);
    if ( opts & FLAGS_R_TX_PWR_BIT ) head += sizeof(((RangerHeaderStruct_t *)0)->TX_PWR_value);
    if ( opts & FLAGS_R_ACK_D_BIT )  head += sizeof(((RangerHeaderStruct_t *)0)->ACK_DELAY_value);
    if ( opts & FLAGS_R_DATA_D_BIT ) head += sizeof(((RangerHeaderStruct_t *)0)->DATA_DELAY_value);
    uint8_t positionSize = 0;
    if ( opts & FLAGS_C_POS_BIT) {
        head += decode8u(positionSize, head, buf, validDataSize);
    }
    if ( opts & FLAGS_C_SCIENCE_BIT ) {
        head += sizeof(((RangerHeaderStruct_t *)0)->voltage);
        head += sizeof(((RangerHeaderStruct_t *)0)->temperature);
        head += sizeof(((RangerHeaderStruct_t *)0)->RSSI_start);
        head += sizeof(((RangerHeaderStruct_t *)0)->FP_POWER_start);
        head += sizeof(((RangerHeaderStruct_t *)0)->PA_POWER_start);
    }
    if ( opts & FLAGS_C_TX_TS_BIT) head += sizeof(((RangerHeaderStruct_t *)0)->tx_ts);

    return head + positionSize;
}


void replaceTXTSField(Ranger::ts_t tx_ts, uint8_t *buf, int validDataSize){
    RangerHeaderStruct_t header;

    // first decode to get position size
    decode(&header, buf, validDataSize);

    if (!header.C_TX_TS) return;  // return if C_TX_TS was not set in the original frame, because there is no space to store the new value

    int posSize = 0;
    if (header.C_POS){
        posSize = header.position_size;
    }
    uint8_t pos[posSize];

    // re-decode with adequate position array
    header.position = pos;
    decode(&header, buf, validDataSize);
    header.tx_ts = tx_ts;
    encode(&header, buf, validDataSize);
}

#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
void print(RangerHeaderStruct_t *header, char *sep){
    printf("\"protocol\": %d",header->protocol); printf("%s",sep);
    printf("\"seqnum\": %d",header->protocolSeqnum); printf("%s",sep);
    printf("\"frame type\": %d",header->frameType); printf("%s",sep);
    printf("\"option flags\": [");
    bool first = false;
    if (header->R_TX_PWR) {
        first = true;
        printf("\"R_TX_PWR\"");
    }
    if (header->R_ACK_DELAY) {
        if (first) printf(",");
        first = true;
        printf("\"R_ACK_DELAY\"");
    }
    if (header->R_DATA_DELAY) {
        if (first) printf(",");
        first = true;
        printf("\"R_DATA_DELAY\"");
    }
    if (header->R_SCIENCE) {
        if (first) printf(",");
        first = true;
        printf("\"R_SCIENCE\"");
    }
    if (header->C_SCIENCE) {
        if (first) printf(",");
        first = true;
        printf("\"C_SCIENCE\"");
    }
    if (header->C_POS) {
        if (first) printf(",");
        first = true;
        printf("\"C_POS\"");
    }
    if (header->C_TX_TS) {
        if (first) printf(",");
        first = true;
        printf("\"C_T1\"");
    }
    printf("]");
    if (header->R_TX_PWR) {
        printf("%s",sep); printf("\"TX_PWR_value\": %d", header->TX_PWR_value);
    }
    if (header->R_ACK_DELAY){
        printf("%s",sep); printf("\"ACK_DELAY_value\": %d", header->ACK_DELAY_value);
    }
    if (header->R_DATA_DELAY) {
        printf("%s",sep); printf("\"DATA_DELAY_value\": %d", header->DATA_DELAY_value);
    }
    if (header->C_POS && header->position != nullptr){
        printf("%s",sep); printf("\"Position size\": %d", header->position_size);
    }
    if (header->C_SCIENCE) {
        printf("%s",sep); printf("\"voltage\": %f", (float)header->voltage/100.+3);
        printf("%s",sep); printf("\"temperature\": %f", (float)header->temperature/500.+22.5);
        printf("%s",sep); printf("\"RSSI_start\": %f", header->RSSI_start);
        printf("%s",sep); printf("\"FP_POWER_start\": %f", header->FP_POWER_start);
        printf("%s",sep); printf("\"PA_POWER_start\": %f", header->PA_POWER_start);
    }
    if (header->C_POS) {
        printf("%s",sep); printf("\"position\": \"0x");
        for (int ii=0; header->position && ii < header->position_size; ii++){
            printf("%02X",header->position[ii]);
        }
        printf("\"");
    }
    if (header->C_TX_TS) {
        printf("%s",sep); printf("\"t1\": %ull", header->tx_ts);
    }
}
#endif

bool compare(const RangerHeaderStruct_t *h1, const RangerHeaderStruct_t *h2){
    bool res = true;
    res = res && h1->protocol == h2->protocol;
    res = res && h1->protocolSeqnum == h2->protocolSeqnum;
    res = res && h1->frameType == h2->frameType;
    res = res && h1->R_TX_PWR == h2->R_TX_PWR;
    res = res && h1->R_ACK_DELAY == h2->R_ACK_DELAY;
    res = res && h1->R_DATA_DELAY == h2->R_DATA_DELAY;
    res = res && h1->R_SCIENCE == h2->R_SCIENCE;
    res = res && h1->C_POS == h2->C_POS;
    res = res && h1->C_SCIENCE == h2->C_SCIENCE;
    res = res && h1->C_TX_TS == h2->C_TX_TS;
    res = res && h1->tx_ts == h2->tx_ts;


    if (h1->R_TX_PWR) res = res && h1->TX_PWR_value == h2->TX_PWR_value;
    if (h1->R_ACK_DELAY) res = res && h1->ACK_DELAY_value == h2->ACK_DELAY_value;
    if (h1->R_DATA_DELAY) res = res && h1->DATA_DELAY_value == h2->DATA_DELAY_value;
    if (h1->C_SCIENCE) {
        res = res && h1->voltage == h2->voltage;
        res = res && h1->temperature == h2->temperature;
        res = res && h1->RSSI_start == h2->RSSI_start;
        res = res && h1->FP_POWER_start == h2->FP_POWER_start;
        res = res && h1->PA_POWER_start == h2->PA_POWER_start;
        res = res && h1->position_size == h2->position_size;
    }
    res = res && h1->position_size == h2->position_size;
    if (res && h1->C_POS && h1->position_size ){
        for (int ii = 0; ii < h1->position_size && res; ii++){
            res = res && h1->position[ii] == h2->position[ii];
        }
    }
    return res;
}
