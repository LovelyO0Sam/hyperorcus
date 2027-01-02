
void FUN_0e07bd58(undefined4 param_1,uint param_2,uint param_3,undefined4 param_4)

{
  char cVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  byte bVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  uint uVar8;
  undefined4 uVar9;
  code *pcVar10;
  int iVar11;
  uint uVar12;
  uint local_1c;
  undefined4 local_18;
  undefined4 local_14;
  
  local_1c = param_2;
  local_18 = param_3;
  local_14 = param_4;
  uVar8 = FUN_0e07b6a8(0x33,DAT_0e07beec,param_3,param_4,param_1);
  puVar7 = DAT_0e07bef0;
  puVar6 = DAT_0e07beec;
  if ((uVar8 & 0x10) != 0) {
    DAT_0e07bef0[0xc2] = 0x10;
    puVar7[0x18b] = puVar6 + 4;
    puVar7[0x18c] = 4;
    *puVar7 = 1;
  }
  puVar7 = DAT_0e07bef4;
  if ((int)(uVar8 << 0x1a) < 0) {
    if (*(char *)(DAT_0e07bef4 + 0x18) != '\a') {
      DAT_0e07bef4[3] = (DAT_0e07bef0[0x18d] & 0xffff) >> 1;
      puVar7[4] = 0;
    }
    if ((int)(DAT_0e07bef0[0xc1] << 0x1b) < 0) {
      FUN_0e07b600();
    }
  }
  if (-1 < (int)(uVar8 << 0x1e)) goto LAB_0e07bde6;
  local_18 = puVar7[2];
  cVar1 = *(char *)(puVar7 + 0x18);
  local_1c = local_1c & 0xffffff00;
  local_14 = CONCAT22(local_14._2_2_,(short)puVar7[3]);
  if (cVar1 == '\x06') {
    if ((*(char *)((int)puVar7 + 0x67) != '\0') && (puVar7[4] != 0)) {
      *DAT_0e07bef0 = 1;
    }
    (*(code *)*puVar7)(&local_1c);
    uVar9 = DAT_0e07bef8[1];
    *puVar6 = *DAT_0e07bef8;
    puVar6[1] = uVar9;
    puVar7[4] = 0;
    if (puVar7[2] != 0) goto LAB_0e07bde6;
    DAT_0e07bef0[0x140] = 0;
    *(undefined1 *)(puVar7 + 0x18) = 4;
    local_1c = CONCAT31(local_1c._1_3_,5);
LAB_0e07bde0:
    pcVar10 = (code *)*puVar7;
  }
  else {
    if (cVar1 != '\a') {
      if (cVar1 != '\x03') goto LAB_0e07bde6;
      DAT_0e07bef0[0x140] = 0;
      *(undefined1 *)(puVar7 + 0x18) = 2;
      goto LAB_0e07bde0;
    }
    FUN_0e07b600();
    local_1c = CONCAT31(local_1c._1_3_,2);
    pcVar10 = (code *)puVar7[1];
  }
  (*pcVar10)(&local_1c);
LAB_0e07bde6:
  if ((int)(uVar8 << 0x1f) < 0) {
    switch(*(undefined1 *)(puVar7 + 0x18)) {
    case 3:
      DAT_0e07bef0[1] = 1;
      break;
    case 5:
      local_1c = CONCAT31(local_1c._1_3_,4);
      (*(code *)*puVar7)(&local_1c);
      if ((int)(DAT_0e07bef0[0x17e] << 0x13) < 0) {
        DAT_0e07bef0[1] = 1;
      }
      *(undefined1 *)(puVar7 + 0x18) = 6;
      puVar6 = DAT_0e07bef0;
      if (puVar7[4] != 0) {
        iVar11 = puVar7[5];
        DAT_0e07bef0[0x18b] = puVar7[4];
        puVar6[0x18c] = iVar11 << 1;
      }
    case 6:
      if (puVar7[4] == 0) {
        local_1c = CONCAT31(local_1c._1_3_,3);
        (*(code *)*puVar7)(&local_1c);
      }
      break;
    case 7:
      DAT_0e07bef0[2] = 1;
    }
  }
  if (*(char *)(puVar7 + 0x18) != '\a') {
    uVar8 = FUN_0e07b6a8(DAT_0e07befc & DAT_0e07bef0[0xc1],0);
    for (uVar8 = uVar8 >> 6; uVar8 != 0; uVar8 = uVar8 & ~(1 << uVar12)) {
      bVar3 = (byte)uVar8;
      bVar4 = (byte)(uVar8 >> 8);
      bVar5 = (byte)(uVar8 >> 0x10);
      bVar2 = (byte)(uVar8 >> 0x18);
      uVar12 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1)
                                        << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                     bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                       0x18 | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                               bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                             bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                           bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 0x10 |
                       (uint)(byte)((((((((bVar5 & 1) << 1 | bVar5 >> 1 & 1) << 1 | bVar5 >> 2 & 1)
                                        << 1 | bVar5 >> 3 & 1) << 1 | bVar5 >> 4 & 1) << 1 |
                                     bVar5 >> 5 & 1) << 1 | bVar5 >> 6 & 1) << 1 | bVar5 >> 7) << 8
                       | (uint)(byte)(((bVar2 & 1) << 1 | bVar2 >> 1) << 6));
      local_1c = CONCAT31(local_1c._1_3_,1);
      local_18 = CONCAT31(CONCAT21(local_18._2_2_,~(byte)uVar12),(char)(uVar12 >> 1)) & 0xffff01ff;
      (*(code *)*puVar7)(&local_1c);
    }
  }
  return;
}

