
void FUN_23002870(char *param_1)

{
  char *pcVar1;
  int iVar2;
  char cVar3;
  
  pcVar1 = DAT_230028b8;
  *param_1 = '\x01';
  if (*pcVar1 == '\0') {
    iVar2 = FUN_230038dc(1);
    if (iVar2 == 0) {
      param_1[2] = -0x58;
      cVar3 = *param_1 + '\x01';
    }
    else {
      FUN_23003870(1,param_1 + 2,5);
      cVar3 = *param_1 + '\x05';
    }
  }
  else {
    param_1[2] = -0x56;
    *param_1 = '\x02';
    param_1[3] = *DAT_230028bc;
    cVar3 = '\x03';
  }
  *param_1 = cVar3;
  return;
}

