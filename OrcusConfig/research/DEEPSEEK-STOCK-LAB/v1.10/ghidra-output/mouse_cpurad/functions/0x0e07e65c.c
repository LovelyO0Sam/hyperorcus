
uint FUN_0e07e65c(uint param_1,int param_2,undefined4 param_3)

{
  uint *puVar1;
  uint uVar2;
  uint uVar3;
  uint local_10;
  int local_c;
  undefined4 uStack_8;
  
  if (*DAT_0e07e66c == 0) {
    local_10 = param_1;
    local_c = param_2;
    uStack_8 = param_3;
    FUN_0e07b048(&local_10);
    puVar1 = DAT_0e07a424;
    uVar2 = local_10 - *DAT_0e07a420;
    uVar3 = (local_c - DAT_0e07a420[1]) - (uint)(local_10 < *DAT_0e07a420);
    *DAT_0e07a424 = uVar2;
    puVar1[1] = uVar3;
    return uVar2 >> 5 | uVar3 * 0x8000000;
  }
  return 0;
}

