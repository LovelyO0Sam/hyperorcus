
void FUN_0e073b58(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == -0x46) {
    uVar1 = 0;
    goto LAB_0e073baa;
  }
  if (0x32 < (param_1 + 0x28U & 0xff)) {
switchD_0e073b70_caseD_ffffffd9:
    FUN_0e080a08(DAT_0e073c34);
    goto switchD_0e073b70_caseD_0;
  }
  switch(param_1) {
  case 0:
switchD_0e073b70_caseD_0:
    uVar1 = 0xe;
    break;
  case 1:
    uVar1 = 0xf;
    break;
  case 2:
    uVar1 = 0x16;
    break;
  case 3:
    uVar1 = 0x17;
    break;
  case 4:
    uVar1 = 0x18;
    break;
  case 5:
    uVar1 = 0x19;
    break;
  case 6:
    uVar1 = 0x1a;
    break;
  case 7:
    uVar1 = 0x1b;
    break;
  case 8:
    uVar1 = 0x1c;
    break;
  case 9:
    uVar1 = 0x1d;
    break;
  case 10:
    uVar1 = 0x1f;
    break;
  case -0x28:
    uVar1 = 1;
    break;
  default:
    goto switchD_0e073b70_caseD_ffffffd9;
  case -0x1e:
    uVar1 = 2;
    break;
  case -0x14:
    uVar1 = 3;
    break;
  case -0x10:
    uVar1 = 8;
    break;
  case -0xc:
    uVar1 = 9;
    break;
  case -8:
    uVar1 = 10;
    break;
  case -4:
    uVar1 = 0xb;
    break;
  case -2:
    uVar1 = 0xc;
    break;
  case -1:
    uVar1 = 0xd;
  }
LAB_0e073baa:
  *(undefined4 *)(DAT_0e073c24 + 0x710) = uVar1;
  if (*DAT_0e073c28 == '\0') {
    FUN_0e080a08(DAT_0e073c2c,param_1);
    FUN_0e080a08(DAT_0e073c30,param_1);
    return;
  }
  return;
}

