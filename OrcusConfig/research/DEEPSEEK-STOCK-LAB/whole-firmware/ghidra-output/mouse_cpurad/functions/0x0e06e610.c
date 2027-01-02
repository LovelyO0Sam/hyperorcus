
void FUN_0e06e610(undefined4 param_1)

{
  int iVar1;
  undefined4 *puVar2;
  undefined4 uStack_18;
  undefined4 local_14;
  uint local_10;
  int local_c;
  
  iVar1 = DAT_0e06e654;
  *(uint *)(DAT_0e06e650 + 0x490) = *(uint *)(DAT_0e06e650 + 0x490) | 0x20;
  local_10 = 1;
  local_14 = 0;
  local_c = 0;
  uStack_18 = param_1;
  (**(code **)(*(int *)(iVar1 + 8) + 0x1c))(iVar1,0,&uStack_18);
  puVar2 = DAT_0e06e658;
  do {
  } while ((local_10 & 3) != 0);
  if (local_c == 0) {
    DAT_0e06e658[0x110] = 1;
    *puVar2 = 1;
  }
  return;
}

