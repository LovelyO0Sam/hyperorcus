
int FUN_0e079370(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 0x10);
  iVar1 = FUN_0e080a8a(iVar3,DAT_0e0793b4,param_3,param_4,param_4);
  if (-1 < iVar1) {
    uVar2 = *(uint *)(DAT_0e0793b8 + 0xd8);
    if (uVar2 == 0xffffffff) {
      iVar1 = -0x16;
    }
    else {
      *(uint *)(iVar3 + 0x60) = uVar2 + 0x1f >> 5 | (uint)(0xffffffe0 < uVar2) << 0x1b;
      *(undefined4 *)(iVar3 + 100) = 0;
      FUN_0e085d30(iVar3 + 0x20,DAT_0e0793bc,0);
      iVar1 = 0;
    }
  }
  return iVar1;
}

