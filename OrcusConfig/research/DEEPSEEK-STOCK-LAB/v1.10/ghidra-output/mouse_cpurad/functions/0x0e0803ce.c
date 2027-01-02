
undefined4 FUN_0e0803ce(undefined4 param_1,uint param_2,uint param_3,uint param_4)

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
  FUN_0e06c6f8(0x4b);
  FUN_0e0803b6(0x4b);
  FUN_0e06c6f8(0x4a);
  FUN_0e0803b6(0x4a);
  FUN_0e06c6f8(0x49);
  FUN_0e0803b6(0x49);
  FUN_0e06c6f8(4);
  local_c = 4;
  iVar1 = FUN_0e06c6ac(&local_c);
  *(int *)(iVar1 + 4) = 1 << (local_c & 0xff);
  FUN_0e06c6cc(8,0x120);
  local_10 = extraout_r1;
  iVar1 = FUN_0e06c6ac(&local_10);
  FUN_0e06c6f8(*(uint *)(iVar1 + 0xc) >> (local_10 & 0xff) & 1);
  local_14 = extraout_r1_00;
  iVar1 = FUN_0e06c6ac(&local_14);
  FUN_0e0803b6(*(uint *)(iVar1 + 0xc) >> (local_14 & 0xff) & 1);
  FUN_0e06c6cc(extraout_r1_01);
  FUN_0e06c6cc(0x20);
  return 1;
}

