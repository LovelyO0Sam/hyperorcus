
undefined4 FUN_0e0b4754(undefined1 *param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined8 uVar3;
  undefined2 local_4c;
  undefined1 local_4a;
  undefined1 local_49;
  
  uVar3 = thunk_EXT_FUN_23000738();
  if ((int)uVar3 == 8) {
    local_4a = *param_1;
    local_49 = param_1[1];
    local_4c = 0x103;
    FUN_0e0bb4ec(DAT_0e0b47ac,(int)((ulonglong)uVar3 >> 0x20),0xffffffff,0xffffffff);
    iVar1 = thunk_FUN_23002936(4,&local_4c);
    if (iVar1 == 1) {
      FUN_0e0bb5dc(DAT_0e0b47ac);
      uVar2 = 1;
    }
    else {
      FUN_0e0bb5dc(DAT_0e0b47ac);
      uVar2 = 2;
    }
  }
  else {
    uVar2 = 7;
  }
  return uVar2;
}

