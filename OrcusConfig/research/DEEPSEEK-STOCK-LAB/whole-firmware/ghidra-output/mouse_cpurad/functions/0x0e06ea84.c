
int FUN_0e06ea84(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e06ead8;
  if (((*DAT_0e06ead8 == 1) || (*DAT_0e06eadc != '\x02')) || (param_1 == 0)) {
    iVar2 = 0xff;
  }
  else {
    *DAT_0e06ead8 = 1;
    FUN_0e0885fc(DAT_0e06eae0,param_1,param_2,1,param_4);
    iVar2 = FUN_0e082718(*DAT_0e06eae4,param_2 & 0xffff,DAT_0e06eae0);
    if (iVar2 != 0) {
      *piVar1 = 0;
    }
  }
  return iVar2;
}

