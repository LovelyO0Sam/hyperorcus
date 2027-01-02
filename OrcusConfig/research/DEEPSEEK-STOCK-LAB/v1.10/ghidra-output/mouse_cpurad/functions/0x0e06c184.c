
void FUN_0e06c184(void)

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
  
  pcVar7 = DAT_0e06c348;
  pbVar6 = DAT_0e06c330;
  pbVar5 = DAT_0e06c328;
  bVar1 = *DAT_0e06c328;
  iVar9 = (uint)*(byte *)(DAT_0e06c324 + 4) * 0xe9 + DAT_0e06c324;
  cVar2 = *(char *)(iVar9 + 0x14);
  uVar11 = *(uint *)(DAT_0e06c32c + 0xc) >> 4 & 2;
  uVar10 = (*(uint *)(DAT_0e06c32c + 0xc) & 3) >> 1;
  if (cVar2 == '\0') {
    uVar11 = uVar11 | uVar10;
    bVar4 = (byte)uVar11;
    *DAT_0e06c330 = bVar4;
    pbVar6 = DAT_0e06c334;
    if (uVar11 == bVar1) {
      return;
    }
    *pbVar5 = bVar4;
    uVar10 = (uint)*pbVar6 << 2;
    *pbVar6 = bVar4 | (byte)uVar10;
    uVar11 = uVar11 | uVar10 & 0x3f;
    if (uVar11 == 0x34) {
LAB_0e06c20e:
      uVar11 = (uint)*(byte *)(DAT_0e06c338 + 0x45);
      uVar10 = (uint)*DAT_0e06c33c;
      iVar9 = (short)(ushort)*DAT_0e06c33c * 7 + uVar11 * 0x10;
    }
    else {
      if (uVar11 < 0x35) {
        if (uVar11 != 7) {
          if (uVar11 != 0xb) {
            return;
          }
          goto LAB_0e06c20e;
        }
      }
      else if (uVar11 != 0x38) {
        return;
      }
      uVar11 = (uint)*(byte *)(DAT_0e06c338 + 0x4c);
      uVar10 = (uint)*DAT_0e06c33c;
      iVar9 = uVar10 * 7 + uVar11 * 0x10;
    }
                    /* WARNING: Could not recover jumptable at 0x0e06c20c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*DAT_0e06c344)(*(undefined1 *)(uVar10 * 7 + uVar11 * 0x10 + DAT_0e06c340 + 2),1,uVar11,
                    iVar9 + 4 + DAT_0e06c340);
    return;
  }
  uVar12 = uVar11 | uVar10;
  cVar3 = *DAT_0e06c348;
  bVar4 = (byte)uVar12;
  *DAT_0e06c330 = bVar4;
  puVar8 = DAT_0e06c34c;
  if ((cVar3 != '\0') && (*(ushort *)(iVar9 + 0x15) <= *DAT_0e06c34c)) {
    *pcVar7 = '\0';
    *puVar8 = 0;
  }
  if (uVar12 == bVar1) {
    return;
  }
  *pbVar5 = bVar4;
  pbVar5 = DAT_0e06c334;
  bVar1 = *DAT_0e06c334;
  *DAT_0e06c334 = bVar4 | (byte)((uint)bVar1 << 2);
  if (-1 < (int)((9U >> (uVar11 | uVar10)) << 0x1f)) {
    return;
  }
  uVar12 = uVar12 | (uint)bVar1 << 2 & 0x3f;
  if (cVar2 == '\x01') {
    if ((uVar12 == 0x38) || (uVar12 == 7)) {
LAB_0e06c274:
      if (*pcVar7 == '\0') {
LAB_0e06c2d4:
        *DAT_0e06c34c = 0;
        *pcVar7 = '\x01';
        return;
      }
      *DAT_0e06c34c = 0;
      goto LAB_0e06c27e;
    }
    if ((uVar12 != 0x34) && (uVar12 != 0xb)) goto LAB_0e06c2f2;
LAB_0e06c2b6:
    if (*pcVar7 == '\0') goto LAB_0e06c2d4;
    *DAT_0e06c34c = 0;
LAB_0e06c2c0:
    uVar11 = (uint)*(byte *)(DAT_0e06c338 + 0x45);
    uVar10 = (uint)*DAT_0e06c33c;
    iVar9 = (short)(ushort)*DAT_0e06c33c * 7 + uVar11 * 0x10;
  }
  else {
    if (cVar2 == '\x02') {
      if ((uVar12 == 0x38) || (uVar12 == 7)) goto LAB_0e06c274;
      if (uVar12 != 0x34) {
        if (0x34 < uVar12) goto LAB_0e06c2f2;
LAB_0e06c318:
        if (uVar12 != 0xb) goto LAB_0e06c2f2;
      }
      goto LAB_0e06c2c0;
    }
    if (cVar2 == '\x03') {
      if ((uVar12 == 0x34) || (uVar12 == 0xb)) goto LAB_0e06c2b6;
      if (uVar12 < 0x35) {
        bVar13 = uVar12 == 7;
      }
      else {
LAB_0e06c31e:
        bVar13 = uVar12 == 0x38;
      }
      if (!bVar13) goto LAB_0e06c2f2;
    }
    else {
      if (uVar12 == 0x34) goto LAB_0e06c2c0;
      if (0x34 < uVar12) goto LAB_0e06c31e;
      if (uVar12 != 7) goto LAB_0e06c318;
    }
LAB_0e06c27e:
    uVar11 = (uint)*(byte *)(DAT_0e06c338 + 0x4c);
    uVar10 = (uint)*DAT_0e06c33c;
    iVar9 = uVar10 * 7 + uVar11 * 0x10;
  }
  (*DAT_0e06c344)(*(undefined1 *)(uVar10 * 7 + uVar11 * 0x10 + DAT_0e06c340 + 2),1,uVar11,
                  iVar9 + 4 + DAT_0e06c340);
LAB_0e06c2f2:
  *pbVar5 = *pbVar6;
  return;
}

