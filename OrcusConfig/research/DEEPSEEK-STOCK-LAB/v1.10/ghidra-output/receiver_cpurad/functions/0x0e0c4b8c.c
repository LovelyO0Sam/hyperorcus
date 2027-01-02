
void FUN_0e0c4b8c(char *param_1)

{
  char *pcVar1;
  int iVar2;
  char cVar3;
  
  pcVar1 = DAT_0e0c4bd4;
  *param_1 = '\x01';
  if (*pcVar1 == '\0') {
    iVar2 = FUN_0e0c5bf8(1);
    if (iVar2 == 0) {
      param_1[2] = -0x58;
      cVar3 = *param_1 + '\x01';
    }
    else {
      FUN_0e0c5b8c(1,param_1 + 2,5);
      cVar3 = *param_1 + '\x05';
    }
  }
  else {
    param_1[2] = -0x56;
    *param_1 = '\x02';
    param_1[3] = *DAT_0e0c4bd8;
    cVar3 = '\x03';
  }
  *param_1 = cVar3;
  return;
}

