
int FUN_0e0bd168(int param_1,uint param_2)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  uint uVar5;
  uint extraout_r2;
  int extraout_r3;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  undefined8 uVar11;
  
  iVar10 = 0x1f - LZCOUNT(param_2);
  iVar9 = param_1 + iVar10 * 4;
  if (*(int *)(iVar9 + 0x10) != 0) {
    iVar8 = 3;
    do {
      iVar6 = *(int *)(iVar9 + 0x10);
      uVar11 = FUN_0e0bd0bc(param_1,iVar6);
      iVar7 = (int)((ulonglong)uVar11 >> 0x20);
      param_1 = extraout_r3;
      if (param_2 <= (uint)uVar11) {
        goto LAB_0e0bd196;
      }
      uVar5 = (uint)*(ushort *)(extraout_r3 + iVar6 * 8 + 6);
      iVar8 = iVar8 + -1;
      *(uint *)(iVar9 + 0x10) = uVar5;
    } while ((iVar8 != 0) && (extraout_r2 != uVar5));
  }
  uVar5 = -1 << (0x20U - LZCOUNT(param_2) & 0xff) & *(uint *)(param_1 + 0xc);
  iVar6 = 0;
  if (uVar5 != 0) {
    bVar2 = (byte)uVar5;
    bVar3 = (byte)(uVar5 >> 8);
    bVar4 = (byte)(uVar5 >> 0x10);
    bVar1 = (byte)(uVar5 >> 0x18);
    iVar10 = LZCOUNT((uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 | bVar2 >> 2 & 1) <<
                                      1 | bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1) << 1 |
                                   bVar2 >> 5 & 1) << 1 | bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x18
                     | (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1)
                                        << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                     bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                       0x10 | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                               bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                             bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                           bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 8 |
                     (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1) <<
                                      1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                   bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7));
    iVar7 = *(int *)(param_1 + (iVar10 + 4) * 4);
    iVar6 = iVar7;
LAB_0e0bd196:
    FUN_0e0bd114(param_1,iVar7,iVar10);
  }
  return iVar6;
}

