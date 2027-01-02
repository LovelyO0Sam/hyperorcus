
int FUN_0e07b470(int *param_1,undefined4 *param_2,uint param_3,uint param_4)

{
  int *piVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  undefined4 uVar5;
  bool bVar6;
  
  piVar1 = (int *)(DAT_0e07b4ec + (uint)*(byte *)(param_1 + 1) * 0x14);
  iVar3 = *param_1;
  *(undefined4 *)(iVar3 + 0x704) = *param_2;
  *(uint *)(iVar3 + 0x708) = (uint)*(ushort *)(param_2 + 1) << 1;
  *(undefined4 *)(iVar3 + 0x528) = param_2[2];
  *(undefined4 *)(iVar3 + 0x52c) = param_2[3];
  iVar3 = *param_1;
  *(undefined4 *)(iVar3 + 0x728) = *param_2;
  *(uint *)(iVar3 + 0x72c) = (uint)*(ushort *)(param_2 + 1) << 1;
  *(undefined4 *)(iVar3 + 0x548) = param_2[2];
  *(undefined4 *)(iVar3 + 0x54c) = param_2[3];
  uVar4 = param_3 & 1;
  *(uint *)(*param_1 + 0x514) = uVar4 + (param_3 >> 1);
  if ((int)(param_4 << 0x1f) < 0) {
    uVar5 = 0x10;
  }
  else {
    uVar5 = 0;
    if ((param_4 & 2) != 0) {
      if (uVar4 == 0) {
        uVar5 = 4;
      }
      else {
        uVar5 = 8;
      }
    }
  }
  *(undefined4 *)(*param_1 + 0x200) = uVar5;
  *(undefined1 *)(piVar1 + 2) = 2;
  piVar1[3] = param_4;
  *(undefined4 *)(*param_1 + 0x500) = 1;
  if (*piVar1 != 0) {
    if ((param_4 & 4) == 0) {
      uVar2 = 0x82;
    }
    else {
      uVar2 = 0x92;
    }
    if ((int)(param_4 << 0x1c) < 0) {
      uVar2 = uVar2 | 0x20;
    }
    if ((int)(param_4 << 0x1b) < 0) {
      uVar2 = uVar2 & 0xffffff7f;
    }
    *(uint *)(*param_1 + 0x300) = uVar2;
  }
  bVar6 = (param_4 & 0x80) == 0;
  if (bVar6) {
    param_4 = 1;
  }
  iVar3 = uVar4 * 8 + 0x10;
  if (bVar6) {
    *(uint *)(*param_1 + iVar3) = param_4;
    iVar3 = 0;
  }
  else {
    iVar3 = *param_1 + iVar3;
  }
  return iVar3;
}

