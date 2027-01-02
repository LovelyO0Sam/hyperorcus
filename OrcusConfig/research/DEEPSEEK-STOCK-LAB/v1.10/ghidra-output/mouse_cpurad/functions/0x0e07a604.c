
undefined4 FUN_0e07a604(uint *param_1)

{
  undefined4 uVar1;
  uint uVar2;
  
  uVar2 = *param_1;
  *param_1 = uVar2 & 0x1f;
  if (uVar2 < 0x140) {
    uVar1 = *(undefined4 *)(DAT_0e07a620 + (uVar2 >> 5) * 4);
  }
  else {
    uVar1 = 0;
  }
  return uVar1;
}

