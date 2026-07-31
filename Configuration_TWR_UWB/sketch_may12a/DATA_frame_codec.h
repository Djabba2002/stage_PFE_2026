/*
 * DATA_frame_codec.h
 *
 *  Created on: 17 jan. 2024
 *      Author: Cassandre
 */

#ifndef DATA_FRAME_CODEC_H_
#define DATA_FRAME_CODEC_H_

#include "Ranger_frame_codec.h"


typedef struct DATAStruct_t_t {
        RangerHeaderStruct_t header;
        uint8_t *rawData = nullptr;
        uint16_t dataSize = 0;

}DATAStruct_t;

int encode(DATAStruct_t *frame, uint8_t *buf, int bufSize);
int decode(DATAStruct_t *frame, const uint8_t *buf, int validDataSize);
bool compare(const DATAStruct_t *f1, const DATAStruct_t *f2);
#ifdef STANDALONE_FRAME_COMPILATION_FOR_TESTS
void print(NTWRStartStruct_t *frame, char* sep);
#endif

#endif /* NTWR_FRAME_CODEC_H_ */
