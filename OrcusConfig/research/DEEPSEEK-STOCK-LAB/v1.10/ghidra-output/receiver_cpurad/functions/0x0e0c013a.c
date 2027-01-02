
undefined4 FUN_0e0c013a(int param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  
  iVar2 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  if (param_2 << 0x18 < 0) {
    uVar1 = 0xffffffea;
  }
  else {
    uVar1 = 0;
    *(uint *)(iVar2 + 0x800) = *(uint *)(iVar2 + 0x800) & 0xfffff80f | param_2 << 4;
  }
  return uVar1;
}

