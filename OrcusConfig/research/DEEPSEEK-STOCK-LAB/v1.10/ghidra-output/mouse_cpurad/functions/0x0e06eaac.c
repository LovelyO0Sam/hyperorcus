
int FUN_0e06eaac(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e06eb00;
  if (((*DAT_0e06eb00 == 1) || (*DAT_0e06eb04 != '\x02')) || (param_1 == 0)) {
    iVar2 = 0xff;
  }
  else {
    *DAT_0e06eb00 = 1;
    FUN_0e088668(DAT_0e06eb08,param_1,param_2,1,param_4);
    iVar2 = FUN_0e082784(*DAT_0e06eb0c,param_2 & 0xffff,DAT_0e06eb08);
    if (iVar2 != 0) {
      *piVar1 = 0;
    }
  }
  return iVar2;
}

