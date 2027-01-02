
undefined4 FUN_0e0b78e8(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  
  iVar5 = *(int *)(param_1 + 4);
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  iVar3 = *(int *)(iVar5 + 0x10);
  iVar1 = FUN_0e0bfc40(param_1,0);
  if ((iVar1 == 0) && (iVar1 = FUN_0e0bfc40(param_1,0x80), iVar1 == 0)) {
    (**(code **)(iVar5 + 0x24))(param_1);
    if ((int)((uint)*(byte *)(iVar4 + 0x36a) << 0x1b) < 0) {
      FUN_0e0c072a(param_1,0,1);
      *(undefined2 *)(iVar4 + 0x342) = 0;
      *(byte *)(iVar4 + 0x36a) = *(byte *)(iVar4 + 0x36a) & 0xef;
    }
    *(uint *)(iVar3 + 8) = *(uint *)(iVar3 + 8) & 0xfffffffe;
    *(uint *)(iVar3 + 0x804) = *(uint *)(iVar3 + 0x804) | 2;
    FUN_0e0c06d8(param_1);
    FUN_0e0bfa0c(param_1,0);
    iVar1 = FUN_0e0bfa64();
    if (iVar1 != 0) {
      FUN_0e0b5e40();
    }
    iVar1 = DAT_0e0b7984;
    *(undefined4 *)(DAT_0e0b7984 + 0x308) = 1;
    *(undefined4 *)(iVar1 + 0x400) = 0;
    uVar2 = 0;
  }
  else {
    uVar2 = 0xfffffffb;
  }
  return uVar2;
}

