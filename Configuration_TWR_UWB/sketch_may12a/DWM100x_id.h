/*         DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE
                   Version 2, December 2004

Everyone is permitted to copy and distribute verbatim or modified
copies of this license document, and changing it is allowed as long
as the name is changed.

           DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE
  TERMS AND CONDITIONS FOR COPYING, DISTRIBUTION AND MODIFICATION

 0. You just DO WHAT THE FUCK YOU WANT TO.*/

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

uint64_t getDwMacAddrUint64();
int toNodeID(uint64_t dwMacAddr);
int getNodeID();

uint64_t getNrfCpuIdUint64();
uint16_t toIotlabID(uint8_t *idTab);
uint16_t toIotlabIDUint64(uint64_t cpuid);
uint16_t getIotlabID();

#ifdef __cplusplus
}
#endif
