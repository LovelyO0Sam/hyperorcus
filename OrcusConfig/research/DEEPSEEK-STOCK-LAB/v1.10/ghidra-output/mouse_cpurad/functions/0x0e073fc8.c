
void FUN_0e073fc8(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  char *pcVar2;
  
  puVar1 = DAT_0e074010;
  FUN_0e073a64(param_2);
  puVar1[0x140] = param_1;
  puVar1[0x100] = puVar1[0x100] | 1;
  FUN_0e073b58();
  pcVar2 = DAT_0e074014;
  FUN_0e073e18(param_1,param_3);
  if ((*pcVar2 == '\0') || (FUN_0e073f50(0), *pcVar2 == '\0')) {
    *puVar1 = 1;
  }
  else {
    *DAT_0e074018 = 1;
  }
  return;
}

