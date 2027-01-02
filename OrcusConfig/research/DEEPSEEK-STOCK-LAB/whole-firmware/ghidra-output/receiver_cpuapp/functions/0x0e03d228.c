
void FUN_0e03d228(int *param_1,int param_2)

{
  int *piVar1;
  int iVar2;
  byte *pbVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  int iVar7;
  int iVar8;
  
  iVar2 = DAT_0e03d2d8;
  piVar1 = DAT_0e03d2d4;
  iVar7 = 0;
  piVar6 = DAT_0e03d2d4;
  do {
    if (param_2 <= iVar7) {
      return;
    }
    iVar8 = param_1[1];
    if (iVar8 != 0) {
      iVar5 = *param_1;
      iVar4 = FUN_0e0423de(iVar5);
      iVar8 = FUN_0e0423de(iVar8 + iVar5 + -1);
      pbVar3 = DAT_0e03d2dc;
      if (iVar4 != iVar8) {
        piVar1[iVar7 * 5] = -0x16;
        return;
      }
      *piVar6 = iVar4;
      if (iVar4 == -0x16) {
        return;
      }
      if ((int)(uint)*pbVar3 <= iVar4) {
        return;
      }
      *(int *)(iVar2 + 0x98) = iVar4;
      *(int *)(iVar2 + 0x98) = iVar4;
      *(byte *)(piVar1 + iVar7 * 5 + 3) =
           *(byte *)(piVar1 + iVar7 * 5 + 3) & 0xe0 | (byte)*(undefined4 *)(iVar2 + 0x9c) & 0x1f;
      *(byte *)(piVar1 + iVar7 * 5 + 3) =
           *(byte *)(piVar1 + iVar7 * 5 + 3) & 0x1f |
           (byte)((*(uint *)(iVar2 + 0xa0) >> 1 & 7) << 5);
      piVar6[1] = *(uint *)(iVar2 + 0x9c) & 0xffffffe0;
      piVar6[4] = *(uint *)(iVar2 + 0xa0) & 0xffffffe0;
    }
    iVar7 = iVar7 + 1;
    piVar6 = piVar6 + 5;
    param_1 = param_1 + 3;
  } while( true );
}

