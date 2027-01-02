
int FUN_0e0b2bd4(int param_1,undefined2 param_2)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e0b2c14;
  if (param_1 == 0) {
    iVar2 = 0xff;
  }
  else if (*DAT_0e0b2c14 == 1) {
    iVar2 = 0xfe;
  }
  else {
    FUN_0e0bcf9c(DAT_0e0b2c14,1);
    iVar2 = FUN_0e0bf8d6(*(undefined4 *)(DAT_0e0b2c18 + 0x5c),param_2,param_1);
    if (iVar2 != 0) {
      FUN_0e0bcf9c(piVar1,0);
    }
  }
  return iVar2;
}

