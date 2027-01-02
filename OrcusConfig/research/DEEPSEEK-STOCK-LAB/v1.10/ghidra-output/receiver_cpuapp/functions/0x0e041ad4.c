
undefined4
FUN_0e041ad4(undefined4 *param_1,undefined4 param_2,undefined1 param_3,undefined1 param_4)

{
  undefined4 uVar1;
  undefined1 local_14;
  undefined1 local_13;
  undefined1 local_12;
  undefined1 uStack_11;
  
  uVar1 = *param_1;
  uStack_11 = (undefined1)((uint)param_2 >> 0x18);
  _local_14 = CONCAT12(param_4,CONCAT11(param_3,(char)param_2));
  FUN_0e03f9dc(param_1 + 0x11,param_2,0xffffffff,0xffffffff,param_1);
  uVar1 = FUN_0e041f9a(uVar1,param_1 + 1,&local_14,3);
  thunk_FUN_0e03facc(param_1 + 0x11);
  return uVar1;
}

