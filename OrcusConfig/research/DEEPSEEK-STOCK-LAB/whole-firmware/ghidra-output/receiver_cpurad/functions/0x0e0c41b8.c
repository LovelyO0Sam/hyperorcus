
int FUN_0e0c41b8(int param_1,undefined2 param_2)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e0c4214;
  if (param_1 == 0) {
    iVar2 = 0xff;
  }
  else if (*DAT_0e0c4214 == 0) {
    *DAT_0e0c4214 = 1;
    thunk_FUN_0e0bcf9c(piVar1);
    iVar2 = thunk_FUN_0e0bf8d6(*DAT_0e0c4218,param_2,param_1);
    if (iVar2 == 0) {
      *(short *)(DAT_0e0c421c + 6) = *(short *)(DAT_0e0c421c + 6) + 1;
    }
    else {
      *(short *)(DAT_0e0c421c + 8) = *(short *)(DAT_0e0c421c + 8) + 1;
      thunk_FUN_0e0bcf9c(piVar1,0);
    }
  }
  else {
    iVar2 = 0xfe;
  }
  return iVar2;
}

