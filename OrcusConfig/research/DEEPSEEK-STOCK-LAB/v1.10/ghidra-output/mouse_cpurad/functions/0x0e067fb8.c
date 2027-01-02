
undefined4 FUN_0e067fb8(int param_1,undefined4 *param_2)

{
  undefined4 uVar1;
  
  if (*DAT_0e068018 == '\0') {
    if (param_1 == 0) {
      uVar1 = 5;
    }
    else {
      *DAT_0e06801c = 0;
      *DAT_0e068020 = 0;
      thunk_FUN_0e08064e();
      thunk_FUN_0e0886b6(DAT_0e068024,0,0x70);
      thunk_FUN_0e088668(DAT_0e068024,param_1,0x70);
      *param_2 = DAT_0e068028;
      param_2[1] = DAT_0e06802c;
      param_2[2] = DAT_0e068030;
      FUN_0e067bac();
      uVar1 = 1;
      *DAT_0e068034 = 0;
      *DAT_0e068038 = 0;
      *DAT_0e06803c = 0;
      *DAT_0e068040 = 0;
    }
  }
  else {
    uVar1 = 4;
  }
  return uVar1;
}

