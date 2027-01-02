
undefined4 FUN_0e06dfac(undefined1 param_1,int param_2,uint param_3)

{
  longlong *plVar1;
  int iVar2;
  longlong lVar3;
  
  plVar1 = DAT_0e06e050;
  if (*DAT_0e06e044 == '\0') {
    return 0;
  }
  if (*DAT_0e06e048 != '\x02') {
    return 0;
  }
  if (*DAT_0e06e04c != 0) {
    if (*(int *)((int)DAT_0e06e050 + 4) < (int)(uint)((int)*DAT_0e06e050 == 0)) {
      return 0;
    }
    lVar3 = thunk_FUN_0e07e888();
    lVar3 = FUN_0e0682a8((int)(lVar3 * 1000),(int)((ulonglong)(lVar3 * 1000) >> 0x20),0x7a12,0);
    if ((int)((ulonglong)(lVar3 - *plVar1) >> 0x20) < (int)(uint)((uint)(lVar3 - *plVar1) < 0xbb9))
    {
      return 0;
    }
    FUN_0e06df6c();
  }
  if (((param_2 == 0) || (param_3 == 0)) || (iVar2 = FUN_0e07eaa0(0x18), iVar2 == 0)) {
    return 0;
  }
  if (0xf < param_3) {
    param_3 = 0x10;
  }
  *(char *)(iVar2 + 4) = (char)param_3;
  *(undefined1 *)(iVar2 + 5) = param_1;
  FUN_0e088668(iVar2 + 6,param_2);
  FUN_0e08583c(DAT_0e06e054,iVar2);
  return 1;
}

