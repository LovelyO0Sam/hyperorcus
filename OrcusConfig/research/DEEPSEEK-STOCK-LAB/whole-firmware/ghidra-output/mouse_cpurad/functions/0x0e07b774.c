
void FUN_0e07b774(uint param_1,undefined4 param_2,undefined4 param_3,int param_4,int param_5)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  int *piVar7;
  
  piVar7 = DAT_0e07b830;
  *(undefined1 *)((int)DAT_0e07b830 + 0x65) = 0;
  *(undefined1 *)((int)piVar7 + 0x66) = 0;
  piVar7[2] = 0;
  piVar7[4] = 0;
  *piVar7 = param_5;
  *(char *)((int)piVar7 + 99) = (char)param_1;
  *(undefined2 *)(piVar7 + 7) = 0;
  iVar1 = DAT_0e07b834;
  *(undefined4 *)(DAT_0e07b834 + 0x5f0) = param_2;
  *(undefined4 *)(iVar1 + 0x5f4) = param_3;
  if (param_5 == 0) {
    *(undefined4 *)(iVar1 + 0x300) = 0;
  }
  else {
    *(undefined4 *)(iVar1 + 0x300) = 0x23;
  }
  iVar1 = DAT_0e07b834;
  uVar6 = 0;
  piVar7 = DAT_0e07b830;
  do {
    iVar4 = uVar6 + 0x51;
    if ((1 << (uVar6 & 0xff) & param_1) == 0) {
      *(undefined4 *)(iVar1 + iVar4 * 0x10) = 0;
      *(undefined4 *)(iVar1 + iVar4 * 0x10 + 4) = 0;
      iVar4 = 0;
    }
    else {
      uVar2 = piVar7[8];
      uVar3 = piVar7[9];
      if (uVar2 == 0xffffffff) {
        uVar2 = 0;
      }
      else {
        uVar2 = uVar2 & 0x1f | (uVar2 >> 5) << 8 | 0x40000000;
      }
      *(uint *)(iVar1 + iVar4 * 0x10) = uVar2;
      if (uVar3 == 0xffffffff) {
        uVar2 = 0;
      }
      else {
        uVar2 = uVar3 & 0x1f | (uVar3 >> 5) << 8 | 0x40000000;
      }
      *(uint *)(iVar1 + iVar4 * 0x10 + 4) = uVar2;
      iVar4 = param_4;
    }
    iVar5 = iVar1 + uVar6 * 0x10;
    uVar6 = uVar6 + 1;
    *(uint *)(iVar5 + 0x518) = *(uint *)(iVar5 + 0x518) & 0xfffff7ff | iVar4 << 0xb;
    piVar7 = piVar7 + 2;
  } while (uVar6 != 8);
  return;
}

