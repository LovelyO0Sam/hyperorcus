
void FUN_0e08b864(undefined4 param_1,undefined4 param_2)

{
  char *pcVar1;
  
  pcVar1 = DAT_0e08b898;
  if (*DAT_0e08b898 == '\0') {
    thunk_FUN_0e0886b6(DAT_0e08b89c,0,0x40);
    thunk_FUN_0e088668(DAT_0e08b89c,param_1,param_2);
    *pcVar1 = '\x01';
                    /* WARNING: Could not recover jumptable at 0x0e08f2b0. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*DAT_0e08f2b4)(DAT_0e08b8a0);
    return;
  }
  return;
}

