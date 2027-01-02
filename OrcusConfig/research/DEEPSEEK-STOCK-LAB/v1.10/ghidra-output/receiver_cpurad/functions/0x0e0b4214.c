
void FUN_0e0b4214(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  char *pcVar2;
  
  puVar1 = DAT_0e0b425c;
  FUN_0e0b3cb0(param_2);
  puVar1[0x140] = param_1;
  puVar1[0x100] = puVar1[0x100] | 1;
  FUN_0e0b3da4();
  pcVar2 = DAT_0e0b4260;
  FUN_0e0b4064(param_1,param_3);
  if ((*pcVar2 == '\0') || (FUN_0e0b419c(0), *pcVar2 == '\0')) {
    *puVar1 = 1;
  }
  else {
    *DAT_0e0b4264 = 1;
  }
  return;
}

