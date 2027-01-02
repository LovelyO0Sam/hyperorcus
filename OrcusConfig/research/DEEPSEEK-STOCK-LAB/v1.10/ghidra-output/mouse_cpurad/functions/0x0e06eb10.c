
int FUN_0e06eb10(int param_1,uint param_2)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e06eb64;
  if (((*DAT_0e06eb64 == 1) || (*DAT_0e06eb68 != '\x02')) || (param_1 == 0)) {
    iVar2 = 0xff;
  }
  else {
    *DAT_0e06eb64 = 1;
    FUN_0e088668(DAT_0e06eb6c,param_1,param_2);
    iVar2 = FUN_0e082784(*(undefined4 *)(DAT_0e06eb70 + 0x5c),param_2 & 0xffff,param_1);
    if (iVar2 != 0) {
      *piVar1 = 0;
    }
  }
  return iVar2;
}

