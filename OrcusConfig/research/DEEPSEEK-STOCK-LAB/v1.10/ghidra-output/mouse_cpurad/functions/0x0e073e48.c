
void FUN_0e073e48(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 int param_5)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  
  uVar2 = FUN_0e073a64();
  puVar1 = DAT_0e073ea0;
  FUN_0e073dc4(uVar2,param_4);
  puVar1[0x100] = puVar1[0x100] | DAT_0e073ea4;
  puVar1[0x140] = param_1;
  FUN_0e073b58(param_2);
  FUN_0e073e18(param_1,param_3);
  *DAT_0e073ea8 = 0;
  puVar1[0x86] = 0;
  if (param_5 != 0) {
    puVar1[0x122] = 0x40;
  }
  *DAT_0e073ea0 = 1;
  return;
}

