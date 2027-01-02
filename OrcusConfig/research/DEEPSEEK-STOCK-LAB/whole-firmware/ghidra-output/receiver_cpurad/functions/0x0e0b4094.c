
void FUN_0e0b4094(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 int param_5)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  
  uVar2 = FUN_0e0b3cb0();
  puVar1 = DAT_0e0b40ec;
  FUN_0e0b4010(uVar2,param_4);
  puVar1[0x100] = puVar1[0x100] | DAT_0e0b40f0;
  puVar1[0x140] = param_1;
  FUN_0e0b3da4(param_2);
  FUN_0e0b4064(param_1,param_3);
  *DAT_0e0b40f4 = 0;
  puVar1[0x86] = 0;
  if (param_5 != 0) {
    puVar1[0x122] = 0x40;
  }
  *DAT_0e0b40ec = 1;
  return;
}

