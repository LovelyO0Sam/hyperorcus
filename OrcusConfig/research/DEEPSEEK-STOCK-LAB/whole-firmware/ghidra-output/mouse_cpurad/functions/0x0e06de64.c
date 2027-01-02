
void FUN_0e06de64(uint param_1)

{
  int iVar1;
  undefined1 uVar2;
  
  iVar1 = DAT_0e06de8c;
  if (param_1 != 0) {
    *(undefined4 *)(DAT_0e06de8c + 0xc) = 1;
    if (param_1 == 0x7d) {
      *(undefined4 *)(iVar1 + 0x540) = 0x73;
      uVar2 = 8;
    }
    else {
      *(uint *)(iVar1 + 0x540) = param_1;
      uVar2 = (undefined1)(1000 / param_1);
    }
    *DAT_0e06de90 = uVar2;
  }
  return;
}

