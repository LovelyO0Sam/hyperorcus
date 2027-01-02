
void FUN_0e0b9d44(int *param_1,uint param_2,int param_3)

{
  undefined1 uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  undefined8 uVar6;
  uint local_24;
  int iStack_20;
  
  uVar1 = (undefined1)param_1[1];
  local_24 = param_2;
  iStack_20 = param_3;
  uVar6 = FUN_0e0b9564(uVar1);
  uVar3 = (uint)((ulonglong)uVar6 >> 0x20);
  iVar5 = *param_1;
  if (((int)uVar6 != 0) && (iVar2 = FUN_0e0b9540(uVar1), iVar2 == 0)) {
    uVar3 = FUN_0e0b9520(uVar1);
    iVar2 = (short)uVar3 * 4;
    *(undefined4 *)(iVar5 + iVar2 + 0x100) = 0;
    iVar2 = *param_1 + iVar2;
    *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) | 1;
    if (param_3 != 0) {
      iVar5 = *param_1;
      iVar2 = 1 << (uVar3 & 0xff);
      switch(*(undefined1 *)((uint)*(byte *)(param_1 + 1) * 0xc + DAT_0e0b9e3c + 8)) {
      case 0:
        *(int *)(iVar5 + 0x304) = iVar2;
        break;
      case 1:
        *(int *)(iVar5 + 0x314) = iVar2;
        break;
      case 2:
        *(int *)(iVar5 + 0x324) = iVar2;
        break;
      case 3:
        *(int *)(iVar5 + 0x334) = iVar2;
        break;
      case 4:
        *(int *)(iVar5 + 0x344) = iVar2;
        break;
      case 5:
        *(int *)(iVar5 + 0x354) = iVar2;
        break;
      case 6:
        *(int *)(iVar5 + 0x364) = iVar2;
      }
    }
    return;
  }
  if (-1 < *(int *)(iVar5 + 0x354) << 10) {
    *(undefined4 *)(iVar5 + 0x354) = 0x200000;
  }
  iVar5 = FUN_0e0b9430(uVar3);
  uVar4 = (*(ushort *)(DAT_0e0b9e40 + ((uint)*(byte *)(param_1 + 1) * 0x58 + iVar5 + 8) * 2) & 0x1f)
          >> 2;
  if (uVar4 == 4) {
    iVar5 = 3;
  }
  else if (uVar4 == 5) {
    iVar5 = 2;
  }
  else {
    local_24 = uVar3;
    iVar5 = FUN_0e0b9410(&local_24);
    iVar5 = (*(uint *)(iVar5 + 0xc) >> (local_24 & 0xff) & 1) + 2;
  }
  FUN_0e0c1b8a(uVar3,iVar5);
  return;
}

