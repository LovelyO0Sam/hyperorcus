
void FUN_0e03b344(uint param_1,uint param_2,uint param_3,uint param_4)

{
  uint uVar1;
  
  if (param_1 == 0x44) {
    if (((param_2 == 0x44) && (param_3 == 0x44)) && (param_4 == 0x44)) {
      return;
    }
    if (((*DAT_0e03b3fc != '\x01') || (*DAT_0e03b400 == '\x04')) || (*DAT_0e03b400 != '\x01'))
    goto LAB_0e03b390;
LAB_0e03b3e2:
    uVar1 = 0x167;
    if ((param_2 == 0x167) || (param_3 == 0)) goto LAB_0e03b390;
  }
  else {
    if (*DAT_0e03b3fc != '\x01') goto LAB_0e03b390;
    if (*DAT_0e03b400 != '\x04') {
      if ((*DAT_0e03b400 != '\x01') || (param_1 == 0)) goto LAB_0e03b390;
      goto LAB_0e03b3e2;
    }
    uVar1 = 0x123;
    if ((param_2 == 0x123) || (param_3 == 0x44)) goto LAB_0e03b390;
  }
  if (param_4 != uVar1) {
    return;
  }
LAB_0e03b390:
  FUN_0e0412cc(0x2a);
  FUN_0e0412e6((param_1 & 0xffff) >> 8);
  FUN_0e0412e6(param_1 & 0xff);
  FUN_0e0412e6((param_2 & 0xffff) >> 8);
  FUN_0e0412e6(param_2 & 0xff);
  FUN_0e0412cc(0x2b);
  FUN_0e0412e6((param_3 & 0xffff) >> 8);
  FUN_0e0412e6(param_3 & 0xff);
  FUN_0e0412e6((param_4 & 0xffff) >> 8);
  FUN_0e0412e6(param_4 & 0xff);
  FUN_0e0412cc(0x2c);
  return;
}

