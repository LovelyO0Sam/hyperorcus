
void FUN_0e06c2c8(void)

{
  byte bVar1;
  char cVar2;
  char cVar3;
  byte bVar4;
  byte *pbVar5;
  byte *pbVar6;
  char *pcVar7;
  ushort *puVar8;
  int iVar9;
  uint uVar10;
  uint uVar11;
  uint uVar12;
  bool bVar13;
  
  pcVar7 = DAT_0e06c48c;
  pbVar6 = DAT_0e06c474;
  pbVar5 = DAT_0e06c46c;
  bVar1 = *DAT_0e06c46c;
  iVar9 = (uint)*(byte *)(DAT_0e06c468 + 4) * 0xe9 + DAT_0e06c468;
  cVar2 = *(char *)(iVar9 + 0x14);
  uVar11 = *(uint *)(DAT_0e06c470 + 0xc) >> 4 & 2;
  uVar10 = (*(uint *)(DAT_0e06c470 + 0xc) & 3) >> 1;
  if (cVar2 == '\0') {
    uVar11 = uVar11 | uVar10;
    bVar4 = (byte)uVar11;
    *DAT_0e06c474 = bVar4;
    pbVar6 = DAT_0e06c478;
    if (uVar11 == bVar1) {
      return;
    }
    *pbVar5 = bVar4;
    uVar10 = (uint)*pbVar6 << 2;
    *pbVar6 = bVar4 | (byte)uVar10;
    uVar11 = uVar11 | uVar10 & 0x3f;
    if (uVar11 == 0x34) {
LAB_0e06c352:
      uVar11 = (uint)*(byte *)(DAT_0e06c47c + 0x45);
      uVar10 = (uint)*DAT_0e06c480;
      iVar9 = (short)(ushort)*DAT_0e06c480 * 7 + uVar11 * 0x10;
    }
    else {
      if (uVar11 < 0x35) {
        if (uVar11 != 7) {
          if (uVar11 != 0xb) {
            return;
          }
          goto LAB_0e06c352;
        }
      }
      else if (uVar11 != 0x38) {
        return;
      }
      uVar11 = (uint)*(byte *)(DAT_0e06c47c + 0x4c);
      uVar10 = (uint)*DAT_0e06c480;
      iVar9 = uVar10 * 7 + uVar11 * 0x10;
    }
    (*DAT_0e06c488)(*(undefined1 *)(uVar10 * 7 + uVar11 * 0x10 + DAT_0e06c484 + 2),1,uVar11,
                    iVar9 + 4 + DAT_0e06c484);
    return;
  }
  uVar12 = uVar11 | uVar10;
  cVar3 = *DAT_0e06c48c;
  bVar4 = (byte)uVar12;
  *DAT_0e06c474 = bVar4;
  puVar8 = DAT_0e06c490;
  if ((cVar3 != '\0') && (*(ushort *)(iVar9 + 0x15) <= *DAT_0e06c490)) {
    *pcVar7 = '\0';
    *puVar8 = 0;
  }
  if (uVar12 == bVar1) {
    return;
  }
  *pbVar5 = bVar4;
  pbVar5 = DAT_0e06c478;
  bVar1 = *DAT_0e06c478;
  *DAT_0e06c478 = bVar4 | (byte)((uint)bVar1 << 2);
  if (-1 < (int)((9U >> (uVar11 | uVar10)) << 0x1f)) {
    return;
  }
  uVar12 = uVar12 | (uint)bVar1 << 2 & 0x3f;
  if (cVar2 == '\x01') {
    if ((uVar12 == 0x38) || (uVar12 == 7)) {
LAB_0e06c3b8:
      if (*pcVar7 == '\0') {
LAB_0e06c418:
        *DAT_0e06c490 = 0;
        *pcVar7 = '\x01';
        return;
      }
      *DAT_0e06c490 = 0;
      goto LAB_0e06c3c2;
    }
    if ((uVar12 != 0x34) && (uVar12 != 0xb)) goto LAB_0e06c436;
LAB_0e06c3fa:
    if (*pcVar7 == '\0') goto LAB_0e06c418;
    *DAT_0e06c490 = 0;
LAB_0e06c404:
    uVar11 = (uint)*(byte *)(DAT_0e06c47c + 0x45);
    uVar10 = (uint)*DAT_0e06c480;
    iVar9 = (short)(ushort)*DAT_0e06c480 * 7 + uVar11 * 0x10;
  }
  else {
    if (cVar2 == '\x02') {
      if ((uVar12 == 0x38) || (uVar12 == 7)) goto LAB_0e06c3b8;
      if (uVar12 != 0x34) {
        if (0x34 < uVar12) goto LAB_0e06c436;
LAB_0e06c45c:
        if (uVar12 != 0xb) goto LAB_0e06c436;
      }
      goto LAB_0e06c404;
    }
    if (cVar2 == '\x03') {
      if ((uVar12 == 0x34) || (uVar12 == 0xb)) goto LAB_0e06c3fa;
      if (uVar12 < 0x35) {
        bVar13 = uVar12 == 7;
      }
      else {
LAB_0e06c462:
        bVar13 = uVar12 == 0x38;
      }
      if (!bVar13) goto LAB_0e06c436;
    }
    else {
      if (uVar12 == 0x34) goto LAB_0e06c404;
      if (0x34 < uVar12) goto LAB_0e06c462;
      if (uVar12 != 7) goto LAB_0e06c45c;
    }
LAB_0e06c3c2:
    uVar11 = (uint)*(byte *)(DAT_0e06c47c + 0x4c);
    uVar10 = (uint)*DAT_0e06c480;
    iVar9 = uVar10 * 7 + uVar11 * 0x10;
  }
  (*DAT_0e06c488)(*(undefined1 *)(uVar10 * 7 + uVar11 * 0x10 + DAT_0e06c484 + 2),1,uVar11,
                  iVar9 + 4 + DAT_0e06c484);
LAB_0e06c436:
  *pbVar5 = *pbVar6;
  return;
}

