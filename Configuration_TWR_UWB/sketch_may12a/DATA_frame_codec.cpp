/*
 * DATA_frame_codec.cpp
 *
 *  Created on: 17 jan. 2024
 *      Author: Cassandre
 */

#include "DATA_frame_codec.h"

#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
#include <stdio.h>
#endif

int encode(DATAStruct_t *frame, uint8_t *buf, int bufSize) {
    int head = 0;
    frame->header.protocol = Ranger::protocols_e::PROTOCOL_DATA;
    head += encode( &frame->header, buf, bufSize);
    head += encode16( frame->dataSize, head, buf, bufSize);
    int ii = 0;
    while ( head < bufSize  && ii < frame->dataSize ) {
        buf[head++] = frame->rawData[ii++];
    }
    return head;
}
int decode(DATAStruct_t *frame, const uint8_t *buf, int validDataSize) {
    int head = 0;
    head += decode( &frame->header, buf, validDataSize);
    head += decode16u(frame->dataSize, head, buf, validDataSize);
    if ( frame->dataSize== 0 || !frame->rawData) return head;
    int ii = 0;
    while ( head < validDataSize && ii < frame->dataSize ) {
        frame->rawData[ii++] = buf[head++];
    }
    return head;
}
bool compare(const DATAStruct_t *f1, const DATAStruct_t *f2) {
    bool res = compare( &f1->header, &f2->header);
    res = res && f1->dataSize== f2->dataSize;
    for ( int ii = 0 ; ii < f1->dataSize && res ; ii++){
        res = res && f1->rawData[ii] == f1->rawData[ii];
    }
    return res;
}

#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
void print(NTWRStartStruct_t *frame, char* sep){
    print(&frame->header, sep);
    int ii = 0;
    printf("%s\"addresses\": [", sep);
    while ( frame->addresses && ii < frame->numAddresses ) {
        if (ii) printf(", ",sep);
        printf("\"0x%04X\"",frame->addresses[ii++]);
    }
    printf("]");
}
#endif
