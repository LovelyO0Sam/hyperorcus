
void FUN_0e073fa0(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  char *pcVar2;
  
  puVar1 = DAT_0e073fe8;
  FUN_0e073a3c(param_2);
  puVar1[0x140] = param_1;
  puVar1[0x100] = puVar1[0x100] | 1;
  FUN_0e073b30();
  pcVar2 = DAT_0e073fec;
  FUN_0e073df0(param_1,param_3);
  if ((*pcVar2 == '\0') || (FUN_0e073f28(0), *pcVar2 == '\0')) {
    *puVar1 = 1;
  }
  else {
    *DAT_0e073ff0 = 1;
  }
  return;
}

