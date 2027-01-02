
undefined4 FUN_0e0b45f8(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 extraout_r2;
  undefined4 uStack_c;
  
  iVar1 = DAT_0e0b4644;
  uStack_c = param_2;
  thunk_EXT_FUN_23000754((int)&uStack_c + 2);
  thunk_EXT_FUN_230007a4(iVar1);
  thunk_EXT_FUN_2300077c((int)&uStack_c + 1);
  *(undefined2 *)(iVar1 + 0x48) = 0x37b0;
  *(undefined2 *)(iVar1 + 0x4a) = uStack_c._2_2_;
  *(undefined1 *)(iVar1 + 0x4c) = uStack_c._1_1_;
  puVar2 = DAT_0e0b4648;
  *(undefined1 *)(iVar1 + 0x46) = 1;
  *puVar2 = 1;
  FUN_0e0b3b10(4,0,extraout_r2,puVar2,param_1);
  return 1;
}

