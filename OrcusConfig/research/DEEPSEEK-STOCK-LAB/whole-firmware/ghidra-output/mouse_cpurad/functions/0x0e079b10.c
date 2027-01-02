
uint FUN_0e079b10(undefined4 param_1,uint param_2,undefined4 param_3)

{
  uint uVar1;
  uint uVar2;
  uint local_18;
  uint local_14;
  undefined4 uStack_10;
  
  if (7 < param_2) {
    param_2 = 8;
  }
  uVar1 = *(uint *)(DAT_0e079b48 + 0x10);
  uVar2 = *(uint *)(DAT_0e079b48 + 0x14);
  local_14 = uVar1 << 0x18 | (uVar1 >> 8 & 0xff) << 0x10 | (uVar1 >> 0x10 & 0xff) << 8 |
             uVar1 >> 0x18;
  local_18 = uVar2 << 0x18 | ((uVar2 & 0xff00) >> 8) << 0x10 |
             (((*(uint *)(DAT_0e079b48 + 0x18) & 0xff) << 0x10 | uVar2 & 0xff0000) >> 0x10) << 8 |
             (uVar2 | *(int *)(DAT_0e079b48 + 0x28) << 0x18) >> 0x18;
  uStack_10 = param_3;
  FUN_0e0885fc(param_1,&local_18,param_2);
  return param_2;
}

