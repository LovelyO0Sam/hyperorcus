
void FUN_0e07b664(uint param_1)

{
  byte bVar1;
  bool bVar2;
  byte bVar3;
  byte bVar4;
  byte bVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  
  iVar6 = DAT_0e07b6a4;
  bVar2 = false;
  uVar7 = (uint)*(byte *)(DAT_0e07b6a4 + 0x62);
  for (; param_1 != 0; param_1 = param_1 & ~uVar9) {
    bVar3 = (byte)param_1;
    bVar4 = (byte)(param_1 >> 8);
    bVar5 = (byte)(param_1 >> 0x10);
    bVar1 = (byte)(param_1 >> 0x18);
    iVar8 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1) <<
                                     1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                  bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18
                    | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 | bVar4 >> 2 & 1)
                                       << 1 | bVar4 >> 3 & 1) << 1 | bVar4 >> 4 & 1) << 1 |
                                    bVar4 >> 5 & 1) << 1 | bVar4 >> 6 & 1) << 1 | bVar4 >> 7) <<
                      0x10 | (uint)(byte)((((((((bVar5 & 1) << 1 | bVar5 >> 1 & 1) << 1 |
                                              bVar5 >> 2 & 1) << 1 | bVar5 >> 3 & 1) << 1 |
                                            bVar5 >> 4 & 1) << 1 | bVar5 >> 5 & 1) << 1 |
                                          bVar5 >> 6 & 1) << 1 | bVar5 >> 7) << 8 |
                    (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1) <<
                                     1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                  bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7));
    uVar9 = 1 << iVar8;
    iVar8 = iVar8 + 4;
    *(undefined4 *)(iVar6 + iVar8 * 8) = 0xffffffff;
    *(undefined4 *)(iVar6 + iVar8 * 8 + 4) = 0xffffffff;
    bVar2 = true;
    uVar7 = uVar7 & ~uVar9;
  }
  if (bVar2) {
    *(char *)(iVar6 + 0x62) = (char)uVar7;
  }
  return;
}

