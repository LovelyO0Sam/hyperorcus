
int FUN_0e06eae8(int param_1,uint param_2)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e06eb3c;
  if (((*DAT_0e06eb3c == 1) || (*DAT_0e06eb40 != '\x02')) || (param_1 == 0)) {
    iVar2 = 0xff;
  }
  else {
    *DAT_0e06eb3c = 1;
    FUN_0e0885fc(DAT_0e06eb44,param_1,param_2);
    iVar2 = FUN_0e082718(*(undefined4 *)(DAT_0e06eb48 + 0x5c),param_2 & 0xffff,param_1);
    if (iVar2 != 0) {
      *piVar1 = 0;
    }
  }
  return iVar2;
}

