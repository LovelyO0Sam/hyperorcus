
void FUN_0e073e20(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 int param_5)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  
  uVar2 = FUN_0e073a3c();
  puVar1 = DAT_0e073e78;
  FUN_0e073d9c(uVar2,param_4);
  puVar1[0x100] = puVar1[0x100] | DAT_0e073e7c;
  puVar1[0x140] = param_1;
  FUN_0e073b30(param_2);
  FUN_0e073df0(param_1,param_3);
  *DAT_0e073e80 = 0;
  puVar1[0x86] = 0;
  if (param_5 != 0) {
    puVar1[0x122] = 0x40;
  }
  *DAT_0e073e78 = 1;
  return;
}

