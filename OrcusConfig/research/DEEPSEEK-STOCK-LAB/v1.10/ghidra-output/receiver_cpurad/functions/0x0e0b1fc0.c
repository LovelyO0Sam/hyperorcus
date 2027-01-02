
undefined4 FUN_0e0b1fc0(undefined4 *param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  
  if (param_1 == (undefined4 *)0x0) {
    uVar1 = 5;
  }
  else {
    FUN_0e0b1c14();
    *DAT_0e0b2008 = 0;
    *DAT_0e0b200c = 0;
    thunk_FUN_0e0bd0a4();
    thunk_FUN_0e0c2814(DAT_0e0b2010,0,0x40);
    puVar4 = param_1 + 0x10;
    puVar3 = DAT_0e0b2010;
    do {
      uVar1 = *param_1;
      uVar2 = param_1[1];
      param_1 = param_1 + 2;
      *puVar3 = uVar1;
      puVar3[1] = uVar2;
      puVar3 = puVar3 + 2;
    } while (param_1 != puVar4);
    thunk_FUN_0e0c2034(DAT_0e0b2014);
    uVar1 = 1;
  }
  return uVar1;
}

