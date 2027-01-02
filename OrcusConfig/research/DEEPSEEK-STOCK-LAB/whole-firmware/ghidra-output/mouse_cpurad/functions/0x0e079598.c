
undefined4 FUN_0e079598(int param_1,undefined4 param_2,undefined4 *param_3)

{
  uint uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  
  uVar1 = FUN_0e0793e8();
  if ((int)uVar1 < 0) {
switchD_0e0795b8_default:
    uVar2 = 0xffffffea;
  }
  else {
    switch(*(undefined1 *)(DAT_0e0795e0 + (uVar1 & 0xff) * 4 + 2)) {
    case 3:
    case 4:
      uVar3 = 200;
      break;
    case 5:
    case 6:
    case 7:
    case 8:
    case 10:
    case 0xb:
      uVar3 = *(undefined4 *)(*(int *)(param_1 + 0x10) + 0x110);
      break;
    case 9:
      uVar3 = *(undefined4 *)(*(int *)(param_1 + 0x10) + 0x10c);
      break;
    default:
      goto switchD_0e0795b8_default;
    }
    uVar2 = 0;
    *param_3 = uVar3;
  }
  return uVar2;
}

