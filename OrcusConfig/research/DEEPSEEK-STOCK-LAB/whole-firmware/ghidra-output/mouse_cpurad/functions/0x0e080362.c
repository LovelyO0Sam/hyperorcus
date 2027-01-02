
undefined4 FUN_0e080362(undefined4 param_1,uint param_2,uint param_3,uint param_4)

{
  int iVar1;
  uint extraout_r1;
  uint extraout_r1_00;
  undefined4 extraout_r1_01;
  uint local_14;
  uint local_10;
  uint local_c;
  
  local_14 = param_2;
  local_10 = param_3;
  local_c = param_4;
  FUN_0e06c6c4(0x4b);
  FUN_0e08034a(0x4b);
  FUN_0e06c6c4(0x4a);
  FUN_0e08034a(0x4a);
  FUN_0e06c6c4(0x49);
  FUN_0e08034a(0x49);
  FUN_0e06c6c4(4);
  local_c = 4;
  iVar1 = FUN_0e06c678(&local_c);
  *(int *)(iVar1 + 4) = 1 << (local_c & 0xff);
  FUN_0e06c698(8,0x120);
  local_10 = extraout_r1;
  iVar1 = FUN_0e06c678(&local_10);
  FUN_0e06c6c4(*(uint *)(iVar1 + 0xc) >> (local_10 & 0xff) & 1);
  local_14 = extraout_r1_00;
  iVar1 = FUN_0e06c678(&local_14);
  FUN_0e08034a(*(uint *)(iVar1 + 0xc) >> (local_14 & 0xff) & 1);
  FUN_0e06c698(extraout_r1_01);
  FUN_0e06c698(0x20);
  return 1;
}

