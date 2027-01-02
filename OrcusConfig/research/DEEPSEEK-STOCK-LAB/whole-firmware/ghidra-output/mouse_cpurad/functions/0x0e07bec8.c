
undefined4 FUN_0e07bec8(uint *param_1,uint *param_2)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  byte bVar5;
  undefined4 uVar6;
  uint uVar7;
  uint uVar8;
  undefined4 *puVar9;
  uint uVar10;
  uint uVar11;
  
  uVar10 = *param_1;
  uVar7 = *param_2;
  if ((uVar10 == DAT_0e07bf78) || (uVar10 == DAT_0e07bf80)) {
    uVar8 = DAT_0e07bf7c;
  }
  else if ((uVar10 == DAT_0e07bf84) ||
          ((uVar10 == DAT_0e07bf84 + 0x1000 || (uVar10 == DAT_0e07bf84 + 0x2000)))) {
    uVar8 = DAT_0e07bf90;
  }
  else {
    uVar8 = DAT_0e07bf88;
  }
  uVar11 = uVar8 / uVar7;
  if ((((uVar8 == uVar7 * uVar11) && (uVar7 <= uVar8)) && ((uVar11 - 1 & uVar11) == 0)) &&
     (uVar8 / uVar7 < 0x201)) {
    uVar8 = uVar8 / uVar7;
    bVar3 = (byte)uVar8;
    bVar4 = (byte)(uVar8 >> 8);
    bVar5 = (byte)(uVar8 >> 0x10);
    bVar2 = (byte)(uVar8 >> 0x18);
    bVar1 = *(byte *)((int)param_2 + 5);
    *(uint *)(uVar10 + 0x504) = (byte)param_2[1] & 3 | *(uint *)(uVar10 + 0x504) & 0xfffffffc;
    *(uint *)(uVar10 + 0x508) = *(uint *)(uVar10 + 0x508) & 0xfffffffc | bVar1 & 3;
    *(int *)(uVar10 + 0x510) =
         LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1) << 1 |
                                 bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1
                              | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                 (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 | bVar4 >> 2 & 1) << 1 |
                                 bVar4 >> 3 & 1) << 1 | bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1
                              | bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 0x10 |
                 (uint)(byte)((((((((bVar5 & 1) << 1 | bVar5 >> 1 & 1) << 1 | bVar5 >> 2 & 1) << 1 |
                                 bVar5 >> 3 & 1) << 1 | bVar5 >> 4 & 1) << 1 | bVar5 >> 5 & 1) << 1
                              | bVar5 >> 6 & 1) << 1 | bVar5 >> 7) << 8 |
                 (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 | bVar2 >> 2 & 1) << 1 |
                                 bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1) << 1 | bVar2 >> 5 & 1) << 1
                              | bVar2 >> 6 & 1) << 1 | bVar2 >> 7));
    uVar7 = *param_1;
    puVar9 = (undefined4 *)(uVar7 + 0x140);
    do {
      *puVar9 = 0;
      puVar9 = puVar9 + 1;
    } while (puVar9 != (undefined4 *)(uVar7 + 0x160));
    FUN_0e0757e4((uVar7 & 0x1fffff) >> 0xc);
    uVar6 = DAT_0e07bf94;
  }
  else {
    uVar6 = DAT_0e07bf8c;
  }
  return uVar6;
}

