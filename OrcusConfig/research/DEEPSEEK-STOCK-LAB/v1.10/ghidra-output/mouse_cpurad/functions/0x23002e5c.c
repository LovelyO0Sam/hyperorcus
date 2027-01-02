
void FUN_23002e5c(undefined4 param_1,undefined4 param_2)

{
  char *pcVar1;
  
  pcVar1 = DAT_23002e90;
  if (*DAT_23002e90 == '\0') {
    thunk_FUN_0e0886b6(DAT_23002e94,0,0x40);
    thunk_FUN_0e088668(DAT_23002e94,param_1,param_2);
    *pcVar1 = '\x01';
                    /* WARNING: Could not recover jumptable at 0x230068a8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*DAT_230068ac)(DAT_23002e98);
    return;
  }
  return;
}

